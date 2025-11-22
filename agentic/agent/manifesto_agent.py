from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, List

import google.generativeai as genai

from agentic.ai.client import AIClient
from agentic.ai.perplexity_client import PerplexityClient
from agentic.config import AgentConfig, ensure_schema
from agentic.db import DatabaseProvider
from agentic.repositories.log_repository import LogRepository
from agentic.repositories.manifesto_repository import ManifestoRepository
from agentic.tools.compare_parties import ComparePartiesTool
from agentic.tools.compute_match_score import ComputeMatchScoreTool
from agentic.tools.registry import ToolRegistry
from agentic.tools.search_manifesto import SearchManifestoTool
from agentic.tools.validate_answer_quality import ValidateAnswerQualityTool


class ManifestoAgent:
    def __init__(self, api_key: str, db_path: str = 'manifesto_mvp.db', provider: str = 'gemini'):
        config = AgentConfig(api_key=api_key, db_path=db_path, provider=provider)
        ensure_schema(config.db_path)

        self._db = DatabaseProvider(config.db_path)
        self._manifestos = ManifestoRepository(self._db)
        self._logs = LogRepository(self._db)
        self._ai = PerplexityClient(config) if config.provider == 'perplexity' else AIClient(config)

        self.conversation_history: List[str] = []
        self.user_context: Dict[str, Any] = {}

        tools = [
            SearchManifestoTool(self._manifestos),
            ComputeMatchScoreTool(self._manifestos),
            ComparePartiesTool(self._manifestos),
            ValidateAnswerQualityTool(self._ai),
        ]
        self._tool_registry = ToolRegistry(tools)

    def update_user_context(self, key: str, value: Any) -> None:
        self.user_context[key] = value
        self._logs.log_event(
            event_type='context_update',
            session_id='agent_session',
            payload={key: str(value)},
        )

    def get_conversation_summary(self) -> str:
        if not self.conversation_history:
            return "No prior conversation"
        recent = self.conversation_history[-5:]
        summary = "\n".join(
            [f"{'User' if i % 2 == 0 else 'Agent'}: {msg}" for i, msg in enumerate(recent)]
        )
        return f"Recent conversation:\n{summary}"

    def plan_query_strategy(self, user_query: str) -> Dict[str, Any]:
        return self._ai.plan(user_query, self.user_context)

    def process_query(self, user_query: str, enable_planning: bool = True) -> str:
        self.conversation_history.append(user_query)

        context_note = ""
        if enable_planning and len(user_query.split()) > 10:
            plan = self.plan_query_strategy(user_query)
            context_note = f"\n[Agent Plan: {plan.get('reasoning', 'N/A')}]"

        system_prompt = (
            "You are a political analysis agent for Nepal's elections.\n\n"
            "Your capabilities:\n"
            "- Search party manifestos for specific policies\n"
            "- Calculate voter-party compatibility scores\n"
            "- Compare parties objectively\n"
            "- Validate your own responses\n\n"
            "Current user context:\n"
            f"{json.dumps(self.user_context, indent=2)}\n\n"
            f"{self.get_conversation_summary()}\n\n"
            "Rules:\n"
            "1. Use tools when you need specific manifesto data\n"
            "2. Be objective and non-partisan\n"
            "3. Cite sources (party + category)\n"
            "4. Validate important claims\n"
            "5. Remember user priorities from conversation\n\n"
            f"User query: {user_query}"
        )

        if isinstance(self._ai, AIClient):
            chat = self._ai.start_chat()
            response = chat.send_message(system_prompt, tools=self._tool_registry.gemini_tools())

            function_calls_made: List[Dict[str, Any]] = []
            while True:
                parts = getattr(response.candidates[0].content, 'parts', [])
                if not parts or not getattr(parts[0], 'function_call', None):
                    break
                function_call = parts[0].function_call
                function_name = function_call.name
                function_args = dict(function_call.args)
                result = self._tool_registry.execute(function_name, function_args)
                function_calls_made.append({
                    'function': function_name,
                    'args': function_args,
                    'result': str(result)[:200],
                })
                response = chat.send_message(
                    genai.protos.Content(
                        parts=[
                            genai.protos.Part(
                                function_response=genai.protos.FunctionResponse(
                                    name=function_name, response={'result': str(result)}
                                )
                            )
                        ]
                    )
                )
            final_response = response.text or ""
        else:
            # Perplexity path
            final_response, function_calls_made = self._ai.run_with_tools(system_prompt, self._tool_registry)  # type: ignore[attr-defined]
        self.conversation_history.append(final_response)
        self._log_agent_trace(user_query, function_calls_made, final_response)
        return final_response + context_note

    def _log_agent_trace(self, query: str, functions: List[Dict[str, Any]], response: str) -> None:
        trace = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'functions_called': functions,
            'response_preview': response[:300],
        }
        self._logs.log_event('agent_trace', 'agent_session', trace)


