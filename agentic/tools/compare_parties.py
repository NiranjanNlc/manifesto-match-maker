from __future__ import annotations

from typing import Any, Dict, List

from agentic.repositories.manifesto_repository import ManifestoRepository
from agentic.tools.base import Tool


class ComparePartiesTool(Tool):
    def __init__(self, repo: ManifestoRepository):
        self._repo = repo

    @property
    def name(self) -> str:
        return 'compare_parties'

    @property
    def description(self) -> str:
        return 'Compare two parties on specific policy dimensions'

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'party_a': {'type': 'string'},
                'party_b': {'type': 'string'},
                'categories': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'description': 'Categories to compare',
                },
            },
            'required': ['party_a', 'party_b', 'categories'],
        }

    def execute(self, **kwargs) -> str:
        party_a: str = kwargs['party_a']
        party_b: str = kwargs['party_b']
        categories: List[str] = kwargs['categories']
        blocks: List[str] = []
        for category in categories:
            rows = self._repo.get_pair_summaries_by_category(party_a, party_b, category)
            if len(rows) == 2:
                blocks.append(f"\n{category.upper()}:")
                for party_code, summary in rows:
                    blocks.append(f"{party_code}: {summary[:200]}...")
        return "\n".join(blocks)


