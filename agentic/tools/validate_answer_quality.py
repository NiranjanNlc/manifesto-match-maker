from __future__ import annotations

from typing import Any, Dict, Iterable

from agentic.ai.client import AIClient
from agentic.tools.base import Tool


class ValidateAnswerQualityTool(Tool):
    def __init__(self, ai: AIClient):
        self._ai = ai

    @property
    def name(self) -> str:
        return 'validate_answer_quality'

    @property
    def description(self) -> str:
        return 'Self-evaluate the quality and accuracy of a generated response'

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'answer': {'type': 'string', 'description': 'The answer to validate'},
                'criteria': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'description': 'Quality criteria to check',
                },
            },
            'required': ['answer', 'criteria'],
        }

    def execute(self, **kwargs) -> Dict[str, Any]:
        answer: str = kwargs['answer']
        criteria: Iterable[str] = kwargs['criteria']
        return self._ai.evaluate_answer(answer, criteria)


