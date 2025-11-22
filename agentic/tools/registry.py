from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, List

import google.generativeai as genai

from agentic.tools.base import Tool


class ToolRegistry:
    def __init__(self, tools: Iterable[Tool]):
        self._tools_by_name: Dict[str, Tool] = {t.name: t for t in tools}

    def gemini_tools(self) -> List[Any]:
        return [
            genai.protos.Tool(
                function_declarations=[
                    genai.protos.FunctionDeclaration(
                        name=tool.name,
                        description=tool.description,
                        parameters=self._schema_to_gemini(tool.parameters_schema),
                    )
                    for tool in self._tools_by_name.values()
                ]
            )
        ]

    def openai_tools(self) -> List[Dict[str, Any]]:
        """
        OpenAI-style function calling schema (used by Perplexity).
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters_schema,
                },
            }
            for tool in self._tools_by_name.values()
        ]

    def execute(self, name: str, args: Mapping[str, Any]) -> Any:
        tool = self._tools_by_name.get(name)
        if tool is None:
            return f"Unknown function: {name}"
        return tool.execute(**args)

    @staticmethod
    def _schema_to_gemini(schema: Dict[str, Any]) -> Any:
        def map_type(type_str: str) -> Any:
            mapping = {
                'string': genai.protos.Type.STRING,
                'object': genai.protos.Type.OBJECT,
                'array': genai.protos.Type.ARRAY,
                'number': genai.protos.Type.NUMBER,
                'integer': genai.protos.Type.INTEGER,
                'boolean': genai.protos.Type.BOOLEAN,
            }
            return mapping.get(type_str, genai.protos.Type.STRING)

        if schema.get('type') != 'object':
            return genai.protos.Schema(type=map_type(schema.get('type', 'object')))

        properties = {}
        for key, prop in schema.get('properties', {}).items():
            properties[key] = genai.protos.Schema(
                type=map_type(prop.get('type', 'string')),
                description=prop.get('description', ''),
                enum=prop.get('enum'),
                items=genai.protos.Schema(type=map_type(prop['items']['type'])) if prop.get('type') == 'array' and 'items' in prop else None,  # type: ignore[arg-type]
            )

        return genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties=properties,
            required=schema.get('required', []),
        )


