"""Local smoke-pass for normalized legal import previews."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from graph.types import SourceDocument, SourceFragment
from ingestion.chat_observation_ingestion import extract_legal_candidates
from review.claim_repository import ClaimRepository


def _build_bundle_from_preview_document(document: dict[str, Any]) -> dict[str, Any]:
    body_text = str(document["body_text"]).strip()
    source_id = str(document["source_id"])
    source = SourceDocument(
        source_id=source_id,
        source_type=str(document.get("source_type", "law")),
        title=str(document.get("title", source_id)),
        jurisdiction=str(document.get("jurisdiction", "DE")),
        language=str(document.get("language", "de")),
        source_uri_or_ref=str(document.get("source_uri_or_ref", "")),
        published_at=str(document.get("published_at", "")),
        effective_from=str(document.get("effective_from", "")),
        retrieved_at=str(document.get("retrieved_at", "")),
        freshness_note=str(document.get("freshness_note", "")),
        checksum=str(document.get("checksum", source_id)),
    )
    fragment = SourceFragment(
        fragment_id=f"{source_id}:fragment:1",
        source_id=source_id,
        ordinal=1,
        text=body_text,
        language=source.language,
        checksum=f"{source_id}:fragment:1",
    )
    return {
        "source": source,
        "content": body_text,
        "chunks": [body_text],
        "fragments": [fragment],
        "embedding_v1": [],
        "chunk_embeddings_v1": [],
        "embedding_backend_used": "smoke-preview",
        "embedding_routing_mode": "local_only",
        "verification": {"embedding_profile_id": "smoke-preview", "embedding_dimension": 0},
    }


def run_legal_smoke_test(preview_path: str, *, limit: int | None = None) -> dict[str, Any]:
    payload = json.loads(Path(preview_path).read_text(encoding="utf-8"))
    imported_sources = payload.get("imported_sources", [])
    documents = []
    for source in imported_sources:
        documents.extend(source.get("documents", []))
    if limit is not None:
        documents = documents[:limit]

    repository = ClaimRepository()
    processed_documents = 0
    entity_count = 0
    claim_count = 0
    sampled: list[dict[str, Any]] = []

    for document in documents:
        bundle = _build_bundle_from_preview_document(document)
        candidates = extract_legal_candidates(bundle, run_id="local-smoke-run")
        persisted = {
            "entities": [repository.save_candidate_entity(entity) for entity in candidates["entities"]],
            "claims": [repository.save_candidate_claim(claim) for claim in candidates["claims"]],
        }
        processed_documents += 1
        entity_count += len(persisted["entities"])
        claim_count += len(persisted["claims"])
        if len(sampled) < 5 and persisted["claims"]:
            sampled.append(
                {
                    "source_id": document["source_id"],
                    "title": document["title"],
                    "candidate_claim_id": persisted["claims"][0]["candidate_claim_id"],
                    "review_state": persisted["claims"][0]["review_state"],
                    "claim_preview": persisted["claims"][0]["claim_text"][:160],
                }
            )

    return {
        "processed_documents": processed_documents,
        "candidate_entity_count": entity_count,
        "candidate_claim_count": claim_count,
        "sampled_claims": sampled,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local smoke-pass on legal import preview")
    parser.add_argument(
        "--preview",
        default="data/import_preview/legal_xml_import_preview.json",
        help="Path to normalized legal preview JSON",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional document limit for the smoke-pass",
    )
    args = parser.parse_args(argv)

    result = run_legal_smoke_test(args.preview, limit=args.limit)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())
