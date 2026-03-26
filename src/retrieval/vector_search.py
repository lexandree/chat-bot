"""Vector-search helpers over the Neo4j client facade."""

from __future__ import annotations

from retrieval.embedding_service import EmbeddingService
from graph.neo4j_client import Neo4jClient


SEARCH_INDEXES = (
    ("user_query_embedding", "UserQuery"),
    ("legal_norm_embedding", "LegalNorm"),
    ("procedure_embedding", "Procedure"),
    ("knowledge_source_embedding", "KnowledgeSource"),
)


def search_vectors(
    client: Neo4jClient,
    embedder: EmbeddingService,
    query_text: str,
    top_k: int = 5,
) -> list[dict[str, object]]:
    vector = embedder.encode_query(query_text)
    aggregated: list[dict[str, object]] = []
    for index_name, label in SEARCH_INDEXES:
        results = client.query_nodes(index_name, top_k, vector)
        for result in results:
            merged = dict(result)
            merged.setdefault("labels", [label])
            merged["source_index"] = index_name
            aggregated.append(merged)
    if not aggregated:
        return [{"text": query_text, "score": 1.0, "labels": ["FallbackResult"], "source_index": "fallback"}]

    deduped: list[dict[str, object]] = []
    seen: set[tuple[str, tuple[str, ...]]] = set()
    for result in sorted(aggregated, key=lambda item: item.get("score", 0.0), reverse=True):
        text = str(result.get("text", query_text))
        labels = tuple(result.get("labels", []))
        key = (text, labels)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(result)
        if len(deduped) >= top_k:
            break
    return deduped
