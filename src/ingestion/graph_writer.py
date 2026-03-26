"""Graph upsert helpers for canonical entities."""

from __future__ import annotations

from graph.neo4j_client import Neo4jClient
from graph.direct_writer import DirectGraphWriter
from retrieval.embedding_profile import EmbeddingProfile


def write_document_bundle(
    client: Neo4jClient,
    bundle: dict[str, object],
    profile: EmbeddingProfile | None = None,
) -> int:
    writer = DirectGraphWriter(client)
    source = bundle["source"]
    payload = {
        "source_id": source.source_id,
        "source_type": source.source_type,
        "source_uri_or_ref": source.source_ref,
        "title": source.source_ref.split("/")[-1],
        "imported_at": source.imported_at.isoformat(),
        "extractor_version": source.extractor_version,
        "freshness_status": source.freshness_status,
    }
    active_profile = profile or EmbeddingProfile(
        profile_id=str(bundle.get("verification", {}).get("embedding_profile_id", "local-default")),
        provider="jina_local",
        model="local-writer",
        variant="Q8",
        dim=len(bundle.get("embedding_v1", [])),
        normalized=True,
    )
    writer.upsert_embedding_profile(active_profile)
    writer.upsert_node_embedding(
        "KnowledgeSource",
        "source_id",
        source.source_id,
        list(bundle.get("embedding_v1", [])),
        active_profile.profile_id,
        payload,
    )
    return len(bundle.get("chunks", []))
