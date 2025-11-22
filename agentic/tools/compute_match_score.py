from __future__ import annotations

from typing import Any, Dict, List

from agentic.repositories.manifesto_repository import ManifestoRepository
from agentic.tools.base import Tool


class ComputeMatchScoreTool(Tool):
    def __init__(self, repo: ManifestoRepository):
        self._repo = repo

    @property
    def name(self) -> str:
        return 'compute_match_score'

    @property
    def description(self) -> str:
        return 'Calculate compatibility score between voter profile and party manifesto'

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'user_priorities': {
                    'type': 'object',
                    'description': 'Dictionary of category priorities (1-5 scale)',
                },
                'party_code': {
                    'type': 'string',
                    'description': 'Party to evaluate',
                    'enum': ['NC', 'UML', 'MAOIST', 'RSP'],
                },
            },
            'required': ['user_priorities', 'party_code'],
        }

    def execute(self, **kwargs) -> Dict[str, Any]:
        user_priorities: Dict[str, float] = kwargs['user_priorities']
        party_code: str = kwargs['party_code']
        rows = self._repo.get_summaries_for_party(party_code)
        if not rows:
            return {'error': f'No data for {party_code}'}

        total_weights = sum(user_priorities.values()) or 1.0
        total_weighted = 0.0
        category_scores: Dict[str, float] = {}

        for category, summary in rows:
            if category in user_priorities:
                commitment_score = min(len(summary) / 10.0, 100.0)
                weight_fraction = user_priorities[category] / total_weights
                category_scores[category] = commitment_score
                total_weighted += commitment_score * weight_fraction

        return {
            'party_code': party_code,
            'total_score': round(total_weighted, 2),
            'category_scores': category_scores,
        }


