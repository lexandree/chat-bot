"""Notebook-friendly helpers for long-running ingestion jobs."""

from __future__ import annotations

import json

from app.service_preflight import run_service_preflight
from app.settings import load_settings
from ingestion.load_legal_preview import (
    _preview_section_ranges,
    _save_load_report,
    build_progress_notifier,
    delete_documents,
    load_documents,
    load_preview_payload,
    select_documents,
    verify_documents,
    verify_embedding_metadata,
)

try:  # pragma: no cover - runtime integration only
    from neo4j import GraphDatabase
except ImportError:  # pragma: no cover - depends on environment
    GraphDatabase = None


def run_legal_preview_job(
    *,
    mode: str,
    preview: str = "data/import_preview/legal_xml_import_preview.json",
    law_codes: list[str] | None = None,
    progress_every: int = 1,
    embedding_batch_size: int = 4,
    notebook_title: str = "Legal Preview Load",
) -> dict:
    if GraphDatabase is None:
        raise RuntimeError("neo4j driver is not installed")
    settings = load_settings()
    preflight = run_service_preflight(
        settings,
        require_neo4j=True,
        require_local_embeddings=mode == "load",
    )
    if not preflight["ok"]:
        raise RuntimeError(json.dumps(preflight, ensure_ascii=False, indent=2))

    payload = load_preview_payload(preview)
    selected_codes = set(law_codes or []) if law_codes else None
    documents = select_documents(payload, selected_codes)
    if not documents:
        raise RuntimeError("No documents matched the selected preview corpus or law codes.")

    notifier = build_progress_notifier(
        settings,
        notebook=True,
        notebook_title=notebook_title,
    )
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
    )
    try:
        if mode == "load":
            result = load_documents(
                driver,
                documents,
                settings,
                progress_every=progress_every,
                embedding_batch_size=embedding_batch_size,
                notifier=notifier,
            )
            result["selected_law_codes"] = sorted({str(document["law_code"]) for document in documents})
            result["preview_path"] = preview
            result["report_saved_to"] = _save_load_report(result)
            notifier.finish(
                "\n".join(
                    [
                        "Legal preview load SUCCEEDED",
                        f"docs={result['processed_source_document_count']}/{result['source_document_count']}",
                        f"docs/s={result['average_docs_per_second']}",
                        f"tok/s={result['average_tokens_per_second']}",
                        f"report={result['report_saved_to']}",
                    ]
                )
            )
            return result
        with driver.session() as session:
            if mode == "verify":
                law_codes_sorted = sorted({str(document["law_code"]) for document in documents})
                source_ids = [str(document["source_id"]) for document in documents]
                return {
                    "mode": "verify",
                    "selected_law_codes": law_codes_sorted,
                    "verification": verify_documents(
                        session,
                        law_codes_sorted,
                        _preview_section_ranges(documents),
                    ),
                    "embedding_verification": verify_embedding_metadata(session, source_ids),
                }
            if mode == "delete":
                return delete_documents(session, [str(document["source_id"]) for document in documents])
            raise ValueError(f"Unsupported mode: {mode}")
    finally:
        driver.close()
