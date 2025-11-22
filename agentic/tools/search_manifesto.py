from __future__ import annotations

from typing import Any, Dict

from agentic.repositories.manifesto_repository import ManifestoRepository
from agentic.tools.base import Tool


class SearchManifestoTool(Tool):
    def __init__(self, repo: ManifestoRepository):
        self._repo = repo

    @property
    def name(self) -> str:
        return 'search_manifesto'

    @property
    def description(self) -> str:
        return 'Search party manifestos for specific policy information'

    @property
    def parameters_schema(self) -> Dict[str, Any]:
        return {
            'type': 'object',
            'properties': {
                'party_code': {
                    'type': 'string',
                    'description': 'Party code: NC, UML, MAOIST, or RSP',
                    'enum': ['NC', 'UML', 'MAOIST', 'RSP'],
                },
                'category': {
                    'type': 'string',
                    'description': 'Policy category to search',
                    'enum': ['economy', 'education', 'health', 'governance', 'localdev'],
                },
            },
            'required': ['party_code', 'category'],
        }

    def execute(self, **kwargs) -> str:
        party_code: str = kwargs['party_code']
        category: str = kwargs['category']
        summary = self._repo.get_summary(party_code, category)
        if summary:
            return f"Manifesto content for {party_code} - {category}:\n{summary}"
        return f"No data found for {party_code} in {category} category"


