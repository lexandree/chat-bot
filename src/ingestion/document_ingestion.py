"""Curated document ingestion with preserved provenance."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from graph.types import SourceDocument, SourceFragment
from retrieval.embedding_service import EmbeddingService
from ingestion.verification import assert_embedding_profile, assert_local_only_metadata


def ingest_document(
    path: str,
    embedder: EmbeddingService | None = None,
    *,
    source_type: str = "law",
    jurisdiction: str = "DE",
    language: str = "de",
) -> dict[str, object]:
    content = Path(path).read_text(encoding="utf-8")
    embedder = embedder or EmbeddingService()
    chunks = [chunk.strip() for chunk in content.split("\n\n") if chunk.strip()]
    payload = embedder.encode_passage_with_metadata(content)
    assert_local_only_metadata(payload)
    chunk_payloads = [embedder.encode_passage_with_metadata(chunk) for chunk in chunks]
    for chunk_payload in chunk_payloads:
        assert_local_only_metadata(chunk_payload)
    profile = embedder.profile.profile_id if getattr(embedder, "profile", None) else "local-default"
    verification = assert_embedding_profile(payload["embedding"], embedder.dimensions, profile)
    source_id = str(uuid4())
    title = Path(path).stem.replace("_", " ").strip() or Path(path).name
    fragments = [
        SourceFragment(
            fragment_id=f"{source_id}:fragment:{index}",
            source_id=source_id,
            ordinal=index,
            text=chunk,
            language=language,
            checksum=f"{source_id}:{index}",
        )
        for index, chunk in enumerate(chunks, start=1)
    ]
    return {
        "source": SourceDocument(
            source_id=source_id,
            source_type=source_type,
            title=title,
            jurisdiction=jurisdiction,
            language=language,
            source_uri_or_ref=path,
            checksum=source_id,
        ),
        "content": content,
        "embedding_v1": payload["embedding"],
        "chunks": chunks,
        "fragments": fragments,
        "chunk_embeddings_v1": [item["embedding"] for item in chunk_payloads],
        "embedding_backend_used": payload["backend_name"],
        "embedding_routing_mode": payload["routing_mode"],
        "verification": verification,
    }
