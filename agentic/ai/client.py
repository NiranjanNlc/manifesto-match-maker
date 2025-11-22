from __future__ import annotations

import json
from typing import Any, Dict, Iterable

import google.generativeai as genai

from agentic.config import AgentConfig


class AIClient:
    def __init__(self, config: AgentConfig):
        genai.configure(api_key=config.api_key)
        self._reasoning_model = genai.GenerativeModel(
            config.reasoning_model,
            generation_config={
                'temperature': config.temperature,
                'top_p': config.top_p,
                'top_k': config.top_k,
                'max_output_tokens': config.max_output_tokens,
            },
        )
        self._eval_model = genai.GenerativeModel(config.eval_model)

    def start_chat(self):
        return self._reasoning_model.start_chat(history=[])

    def plan(self, user_query: str, user_context: Dict[str, Any]) -> Dict[str, Any]:
        planning_prompt = (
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
        response = self._reasoning_model.generate_content(planning_prompt)
        text = response.text or ""
        try:
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            return json.loads(text.strip())
        except Exception:
            return {'steps': ['search_manifesto', 'compute_match_score'], 'reasoning': 'Default simple plan'}

    def evaluate_answer(self, answer: str, criteria: Iterable[str]) -> Dict[str, Any]:
        validation_prompt = (
            "Evaluate this answer against the following criteria:\n\n"
            f"Answer: {answer}\n\n"
            "Criteria:\n"
            + "\n".join(f"- {c}" for c in criteria)
            + "\n\nFor each criterion, respond with:\n- Score (1-5)\n- Reasoning (one sentence)\n\nFormat as JSON."
        )
        response = self._eval_model.generate_content(validation_prompt)
        text = response.text or ""
        try:
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            return json.loads(text.strip())
        except Exception:
            return {'raw_evaluation': text}


