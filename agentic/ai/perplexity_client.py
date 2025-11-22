from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List, Tuple

from openai import OpenAI

from agentic.config import AgentConfig
from agentic.tools.registry import ToolRegistry


class PerplexityClient:
    """
    Perplexity AI client using OpenAI-compatible Chat Completions.
    """

    def __init__(self, config: AgentConfig):
        self._client = OpenAI(
            api_key=config.api_key,
            base_url="https://api.perplexity.ai",
        )
        # Allow reusing existing model fields
        # Prefer a tool-capable model; fall back to provided one
        self._reasoning_model = (config.reasoning_model or "sonar-reasoning")
        self._eval_model = config.eval_model or self._reasoning_model

    def plan(self, user_query: str, user_context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = (
            "Analyze this user query and create an execution plan.\n\n"
            f'User query: "{user_query}"\n\n'
            f"User context: {json.dumps(user_context, indent=2)}\n\n"
            "Create a step-by-step plan with:\n"
            "1. Required information gathering steps\n"
            "2. Tools to use (available: search_manifesto, compute_match_score, compare_parties)\n"
            "3. Expected outputs\n"
            "4. Final synthesis approach\n\n"
            "Respond in JSON format."
        )
        resp = self._client.chat.completions.create(
            model=self._reasoning_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        content = resp.choices[0].message.content or ""
        try:
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            return json.loads(content.strip())
        except Exception:
            return {'steps': ['search_manifesto', 'compute_match_score'], 'reasoning': 'Default simple plan'}

    def evaluate_answer(self, answer: str, criteria: Iterable[str]) -> Dict[str, Any]:
        prompt = (
            "Evaluate this answer against the following criteria:\n\n"
            f"Answer: {answer}\n\n"
            "Criteria:\n"
            + "\n".join(f"- {c}" for c in criteria)
            + "\n\nFor each criterion, respond with:\n- Score (1-5)\n- Reasoning (one sentence)\n\nFormat as JSON."
        )
        resp = self._client.chat.completions.create(
            model=self._eval_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        content = resp.choices[0].message.content or ""
        try:
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            return json.loads(content.strip())
        except Exception:
            return {'raw_evaluation': content}

    def run_with_tools(self, system_prompt: str, registry: ToolRegistry) -> Tuple[str, List[Dict[str, Any]]]:
        messages: List[Dict[str, Any]] = [{"role": "user", "content": system_prompt}]
        tools = registry.openai_tools()
        function_calls_made: List[Dict[str, Any]] = []

        try:
            for _ in range(12):
                resp = self._client.chat.completions.create(
                    model=self._reasoning_model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto",
                    temperature=0.7,
                )
                choice = resp.choices[0]
                msg = choice.message

                if getattr(msg, "tool_calls", None):
                    messages.append({
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [tc.model_dump() for tc in msg.tool_calls],
                    })
                    for tool_call in msg.tool_calls:
                        name = tool_call.function.name
                        args_json = tool_call.function.arguments or "{}"
                        try:
                            args = json.loads(args_json)
                        except Exception:
                            args = {}
                        result = registry.execute(name, args)
                        function_calls_made.append({
                            'function': name,
                            'args': args,
                            'result': str(result)[:200],
                        })
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": name,
                            "content": str(result),
                        })
                    continue

                final_text = msg.content or ""
                return final_text, function_calls_made
        except Exception as e:
            # If the model rejects tool calling, retry without tools
            if "Tool calling is not supported" in str(e) or "invalid_message" in str(e):
                resp = self._client.chat.completions.create(
                    model=self._reasoning_model,
                    messages=messages,
                    temperature=0.7,
                )
                final_text = resp.choices[0].message.content or ""
                return final_text, function_calls_made
            raise

        return "", function_calls_made

