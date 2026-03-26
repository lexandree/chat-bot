"""Repository layer for graph-backed entities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .neo4j_client import Neo4jClient


@dataclass(slots=True)
class GraphRepository:
    client: Neo4jClient
    label: str
    key_field: str

    def upsert(self, payload: dict[str, Any]) -> dict[str, Any]:
        key = payload[self.key_field]
        query = f"MERGE (n:{self.label} {{{self.key_field}: $key}}) SET n += $payload RETURN n"
        self.client.execute(query, key=key, payload=payload)
        return payload


def build_core_repositories(client: Neo4jClient) -> dict[str, GraphRepository]:
    return {
        "knowledge_source": GraphRepository(client, "KnowledgeSource", "source_id"),
        "legal_norm": GraphRepository(client, "LegalNorm", "norm_id"),
        "procedure": GraphRepository(client, "Procedure", "procedure_id"),
        "requirement": GraphRepository(client, "Requirement", "requirement_id"),
        "benefit": GraphRepository(client, "Benefit", "benefit_id"),
        "authority": GraphRepository(client, "Authority", "authority_id"),
        "user_query": GraphRepository(client, "UserQuery", "query_id"),
        "observation_claim": GraphRepository(client, "ObservationClaim", "claim_id"),
    }

