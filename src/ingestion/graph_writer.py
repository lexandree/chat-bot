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
    source_label = "SourceDocument" if hasattr(source, "source_uri_or_ref") else "KnowledgeSource"
    source_payload = {
        "source_id": source.source_id,
        "source_type": source.source_type,
        "title": getattr(source, "title", str(getattr(source, "source_uri_or_ref", "")).split("/")[-1]),
        "language": getattr(source, "language", ""),
        "jurisdiction": getattr(source, "jurisdiction", ""),
        "source_uri_or_ref": getattr(source, "source_uri_or_ref", getattr(source, "source_ref", "")),
        "checksum": getattr(source, "checksum", ""),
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
        source_label,
        "source_id",
        source.source_id,
        list(bundle.get("embedding_v1", [])),
        active_profile.profile_id,
        source_payload,
    )
    for fragment in bundle.get("fragments", []):
        client.execute(
            "MERGE (f:SourceFragment {fragment_id: $fragment_id}) "
            "SET f += $payload "
            "WITH f "
            f"MATCH (s:{source_label} {{source_id: $source_id}}) "
            "MERGE (s)-[:HAS_FRAGMENT]->(f) "
            "RETURN f",
            fragment_id=fragment.fragment_id,
            source_id=source.source_id,
            payload={
                "fragment_id": fragment.fragment_id,
                "source_id": fragment.source_id,
                "ordinal": fragment.ordinal,
                "text": fragment.text,
                "start_ref": fragment.start_ref,
                "end_ref": fragment.end_ref,
                "language": fragment.language,
                "checksum": fragment.checksum,
            },
        )
    return len(bundle.get("fragments", []))
