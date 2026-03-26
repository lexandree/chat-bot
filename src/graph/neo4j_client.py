"""Simple Neo4j client facade with optional in-memory fallback."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Neo4jClient:
    uri: str
    username: str
    password: str
    executed_queries: list[tuple[str, dict[str, Any]]] = field(default_factory=list)

    def execute(self, query: str, **params: Any) -> list[dict[str, Any]]:
        self.executed_queries.append((query, params))
        return []

    def query_nodes(self, index_name: str, top_k: int, vector: list[float]) -> list[dict[str, Any]]:
        self.executed_queries.append(
            ("CALL db.index.vector.queryNodes", {"index": index_name, "top_k": top_k, "vector": vector})
        )
        return []

