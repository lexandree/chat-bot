"""Load, verify, and delete legal preview corpora in Neo4j."""

from __future__ import annotations

import argparse
from collections import deque
from datetime import UTC, datetime
import json
from pathlib import Path
import re
from statistics import median
import sys
import time
from typing import Any

from app.notebook_progress import NotebookProgressNotifier
from app.progress_notifier import CompositeProgressNotifier
from app.service_preflight import print_service_preflight, run_service_preflight
from app.settings import load_settings
from app.telegram_progress import TelegramProgressNotifier
from graph.schema import build_schema_queries
from ingestion.verification import assert_embedding_profile, assert_local_only_metadata
from retrieval.backend_health import InteractiveBackendState
from retrieval.embedding_backend import EmbeddingBackendRouter
from retrieval.embedding_profile import (
    DOCUMENT_KIND,
    LOCAL_ONLY_ROUTING_MODE,
    EmbeddingBackendConfig,
    EmbeddingProfile,
)
from retrieval.embedding_service import EmbeddingService
from retrieval.llama_server_client import LlamaServerClient, LlamaServerHTTPError

try:
    from neo4j import GraphDatabase
except ImportError:  # pragma: no cover - depends on local environment
    GraphDatabase = None


def load_preview_payload(path: str) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _report_dir() -> Path:
    path = Path("data/import_preview/load_reports")
    path.mkdir(parents=True, exist_ok=True)
    return path


def select_documents(payload: dict[str, Any], law_codes: set[str] | None = None) -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for source in payload.get("imported_sources", []):
        if law_codes and str(source.get("law_code")) not in law_codes:
            continue
        documents.extend(source.get("documents", []))
    return documents


def _fragment_payload(document: dict[str, Any]) -> dict[str, Any]:
    source_id = str(document["source_id"])
    body_text = str(document.get("body_text", "")).strip()
    return {
        "fragment_id": f"{source_id}:fragment:1",
        "source_id": source_id,
        "ordinal": 1,
        "text": body_text,
        "start_ref": str(document.get("section_ref", "")),
        "end_ref": str(document.get("section_ref", "")),
        "language": str(document.get("language", "de")),
        "checksum": f"{source_id}:fragment:1",
    }


def _document_embedding_text(document: dict[str, Any]) -> str:
    header = _document_embedding_header(document)
    body = str(document.get("body_text", "")).strip()
    return "\n".join(part for part in [header, body] if part)


def _document_embedding_header(document: dict[str, Any]) -> str:
    parts = [
        str(document.get("law_code", "")).strip(),
        str(document.get("section_ref", "")).strip(),
        str(document.get("title", "")).strip(),
    ]
    return "\n".join(part for part in parts if part)


def _law_progress_summary(documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_law: dict[str, dict[str, Any]] = {}
    for document in documents:
        law_code = str(document.get("law_code", ""))
        source_id = str(document.get("source_id", ""))
        entry = by_law.setdefault(
            law_code,
            {
                "law_code": law_code,
                "source_document_count": 0,
                "first_source_id": source_id,
                "last_source_id": source_id,
            },
        )
        entry["source_document_count"] += 1
        if source_id < entry["first_source_id"]:
            entry["first_source_id"] = source_id
        if source_id > entry["last_source_id"]:
            entry["last_source_id"] = source_id
    return [by_law[law_code] for law_code in sorted(by_law)]


def _preview_section_ranges(documents: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    ranges: dict[str, dict[str, str]] = {}
    for document in documents:
        law_code = str(document.get("law_code", ""))
        if law_code in ranges:
            continue
        ranges[law_code] = {
            "first_section_ref": str(document.get("section_ref", "")),
            "last_section_ref": str(document.get("section_ref", "")),
            "first_source_id": str(document.get("source_id", "")),
            "last_source_id": str(document.get("source_id", "")),
        }
    for document in documents:
        law_code = str(document.get("law_code", ""))
        if law_code not in ranges:
            continue
        ranges[law_code]["last_section_ref"] = str(document.get("section_ref", ""))
        ranges[law_code]["last_source_id"] = str(document.get("source_id", ""))
    return ranges


def _build_local_passage_embedder(settings) -> EmbeddingService:
    profile = EmbeddingProfile(
        profile_id=settings.embedding_profile_id,
        provider=settings.embedding_provider,
        model=settings.embedding_model,
        variant=settings.embedding_variant,
        dim=settings.embedding_vector_dimensions,
        normalized=settings.embedding_normalized,
        query_task=settings.embedding_query_task,
        document_task=settings.embedding_document_task,
    )
    router = EmbeddingBackendRouter(
        local_client=LlamaServerClient(
            settings.llama_server_url,
            settings.embedding_model,
            timeout_seconds=settings.local_embedding_timeout_seconds,
        ),
        hosted_client=None,
        local_config=EmbeddingBackendConfig(
            backend_name="llama_server_local",
            routing_mode=LOCAL_ONLY_ROUTING_MODE,
            base_url=settings.llama_server_url,
            model_name_or_alias=settings.embedding_model,
        ),
        hosted_config=None,
        health_state=InteractiveBackendState(
            healthcheck_seconds=settings.backend_healthcheck_seconds,
            recovery_successes=settings.backend_recovery_successes,
            failure_threshold=settings.backend_failure_threshold,
        ),
    )
    return EmbeddingService(
        settings.embedding_model,
        dimensions=settings.embedding_vector_dimensions,
        model_path=settings.embedding_model_path,
        normalized=settings.embedding_normalized,
        backend_router=router,
        profile=profile,
    )


def _progress_line(current: int, total: int, width: int = 24) -> str:
    if total <= 0:
        return "[------------------------] 0/0 0.0%"
    ratio = min(max(current / total, 0.0), 1.0)
    filled = int(width * ratio)
    bar = "#" * filled + "-" * (width - filled)
    return f"[{bar}] {current}/{total} {ratio * 100:5.1f}%"


def _format_rate(value: float | None, suffix: str) -> str:
    if value is None:
        return f"{suffix}=n/a"
    return f"{suffix}={value:,.1f}/s"


def _format_eta(seconds: float | None) -> str:
    if seconds is None:
        return "eta=n/a"
    remaining = max(int(round(seconds)), 0)
    minutes, secs = divmod(remaining, 60)
    hours, minutes = divmod(minutes, 60)
    if hours > 0:
        return f"eta={hours:d}:{minutes:02d}:{secs:02d}"
    return f"eta={minutes:02d}:{secs:02d}"


def _render_status_line(
    current: int,
    total: int,
    *,
    started_at: float,
    window_docs_per_second: float | None = None,
    window_token_per_second: float | None = None,
    prompt_tokens: int | None = None,
) -> str:
    elapsed = max(time.perf_counter() - started_at, 1e-9)
    docs_per_second = current / elapsed
    embed_per_second = docs_per_second
    token_rate = (prompt_tokens / elapsed) if prompt_tokens is not None else None
    effective_docs_rate = window_docs_per_second if window_docs_per_second is not None else docs_per_second
    effective_token_rate = window_token_per_second if window_token_per_second is not None else token_rate
    remaining = total - current
    eta_seconds = (remaining / effective_docs_rate) if effective_docs_rate and current < total else 0.0
    return (
        f"{_progress_line(current, total)} "
        f"elapsed={elapsed:,.1f}s "
        f"{_format_eta(eta_seconds if current < total else 0.0)} "
        f"{_format_rate(effective_docs_rate, 'docs')} "
        f"{_format_rate(embed_per_second if window_docs_per_second is None else window_docs_per_second, 'embed')} "
        f"{_format_rate(effective_token_rate, 'tok')}"
    )


def _save_load_report(report: dict[str, Any]) -> str:
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    law_scope = "-".join(report.get("selected_law_codes") or ["all"])
    filename = f"{timestamp}_{law_scope}_load_report.json"
    path = _report_dir() / filename
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


def _item_truncated(item: dict[str, Any]) -> int:
    value = item.get("truncated", 0)
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return int(value)
    return 0


def _exception_chain(exc: BaseException) -> list[BaseException]:
    chain: list[BaseException] = []
    current: BaseException | None = exc
    while current is not None:
        chain.append(current)
        current = current.__cause__  # type: ignore[assignment]
    return chain


def _context_exceeded_details(exc: BaseException) -> tuple[int | None, int | None]:
    text = " ".join(str(part) for part in _exception_chain(exc))
    match = re.search(r"request \((\d+) tokens\) exceeds the available context size \((\d+) tokens\)", text)
    if not match:
        return None, None
    return int(match.group(1)), int(match.group(2))


def _is_context_exceeded_error(exc: BaseException) -> bool:
    return any(
        isinstance(part, LlamaServerHTTPError) and part.is_context_exceeded
        for part in _exception_chain(exc)
    )


def _split_body_text_for_context(
    body_text: str,
    *,
    requested_tokens: int | None,
    context_tokens: int | None,
) -> list[str]:
    words = body_text.split()
    if len(words) <= 1:
        return [body_text]
    if requested_tokens and context_tokens and requested_tokens > 0:
        ratio = context_tokens / requested_tokens
        target_words = max(96, int(len(words) * ratio * 0.85))
    else:
        target_words = max(96, len(words) // 2)
    chunks: list[str] = []
    for index in range(0, len(words), target_words):
        chunks.append(" ".join(words[index : index + target_words]))
    return chunks or [body_text]


def _weighted_average_embeddings(vectors: list[list[float]], weights: list[int]) -> list[float]:
    total_weight = sum(max(weight, 1) for weight in weights)
    if total_weight <= 0:
        raise ValueError("weighted average requires positive weights")
    dimensions = len(vectors[0])
    averaged = [0.0] * dimensions
    for vector, raw_weight in zip(vectors, weights, strict=True):
        weight = max(raw_weight, 1)
        for index, value in enumerate(vector):
            averaged[index] += value * weight
    return [value / total_weight for value in averaged]


def _build_telegram_notifier(settings) -> TelegramProgressNotifier:
    return TelegramProgressNotifier(
        enabled=settings.telegram_progress_enabled,
        bot_token=settings.telegram_bot_token,
        chat_id=settings.telegram_progress_chat_id,
        update_interval_seconds=settings.telegram_progress_update_seconds,
    )


def build_progress_notifier(
    settings,
    *,
    notebook: bool = False,
    notebook_title: str = "Legal Preview Load",
    notebook_update_interval_seconds: int = 5,
):
    notifiers = [
        _build_telegram_notifier(settings),
    ]
    if notebook:
        notifiers.append(
            NotebookProgressNotifier(
                enabled=True,
                title=notebook_title,
                update_interval_seconds=notebook_update_interval_seconds,
            )
        )
    return CompositeProgressNotifier(*notifiers)


def _telegram_status_text(prefix: str, line: str) -> str:
    return f"{prefix}\n{line}"


def _telegram_summary_text(report: dict[str, Any]) -> str:
    status = str(report.get("status", report.get("mode", "finished"))).upper()
    docs = report.get("processed_source_document_count", report.get("source_document_count", 0))
    total = report.get("source_document_count", 0)
    elapsed = report.get("elapsed_seconds", "n/a")
    docs_rate = report.get("average_docs_per_second", "n/a")
    tok_rate = report.get("average_tokens_per_second", "n/a")
    batch_size = report.get("embedding_batch_size", "n/a")
    report_path = report.get("report_saved_to", "")
    error = report.get("error", "")
    lines = [
        f"Legal preview load {status}",
        f"docs={docs}/{total}",
        f"elapsed={elapsed}s",
        f"docs/s={docs_rate}",
        f"tok/s={tok_rate}",
        f"batch_size={batch_size}",
    ]
    if report_path:
        lines.append(f"report={report_path}")
    if error:
        lines.append(f"error={error}")
    return "\n".join(lines)


class LoadPreviewRunError(RuntimeError):
    def __init__(self, message: str, report: dict[str, Any]) -> None:
        super().__init__(message)
        self.report = report


def _chunked(items: list[dict[str, Any]], batch_size: int) -> list[list[dict[str, Any]]]:
    if batch_size <= 0:
        raise ValueError("embedding batch size must be positive")
    return [items[index : index + batch_size] for index in range(0, len(items), batch_size)]


def _text_length_stats(texts: list[str]) -> dict[str, float | int]:
    if not texts:
        return {
            "count": 0,
            "median_chars": 0,
            "max_chars": 0,
            "median_words": 0,
            "max_words": 0,
        }
    char_lengths = [len(text) for text in texts]
    word_lengths = [len(text.split()) for text in texts]
    return {
        "count": len(texts),
        "median_chars": int(round(median(char_lengths))),
        "max_chars": max(char_lengths),
        "median_words": int(round(median(word_lengths))),
        "max_words": max(word_lengths),
    }


def _upsert_embedding_profile(session, profile: EmbeddingProfile) -> None:
    session.run(
        "MERGE (p:EmbeddingProfile {profile_id: $payload.profile_id}) SET p += $payload",
        payload=profile.as_payload(),
    )


def _upsert_node_embedding(
    session,
    *,
    label: str,
    key_field: str,
    key_value: str,
    vector: list[float],
    profile_id: str,
    backend_name: str,
    routing_mode: str,
    model_id: str,
) -> None:
    payload = {
        "embedding_v1": vector,
        "embedding_profile_id": profile_id,
        "embedding_backend_used": backend_name,
        "embedding_routing_mode": routing_mode,
        "embedding_model_id": model_id,
    }
    session.run(
        f"MERGE (n:{label} {{{key_field}: $key_value}}) "
        "SET n += $payload "
        "WITH n "
        "MATCH (p:EmbeddingProfile {profile_id: $profile_id}) "
        "MERGE (n)-[:EMBEDDED_WITH]->(p)",
        key_value=key_value,
        payload=payload,
        profile_id=profile_id,
    )


def _write_source_batch(session, payloads: list[tuple[dict[str, Any], dict[str, Any]]]) -> None:
    for document, fragment_payload in payloads:
        source_payload = {
            "source_id": str(document["source_id"]),
            "law_code": str(document.get("law_code", "")),
            "source_type": str(document.get("source_type", "law")),
            "title": str(document.get("title", "")),
            "section_ref": str(document.get("section_ref", "")),
            "law_name": str(document.get("law_name", "")),
            "jurisdiction": str(document.get("jurisdiction", "DE")),
            "language": str(document.get("language", "de")),
            "source_uri_or_ref": str(document.get("source_uri_or_ref", "")),
            "published_at": str(document.get("published_at", "")),
            "effective_from": str(document.get("effective_from", "")),
            "retrieved_at": str(document.get("retrieved_at", "")),
            "freshness_note": str(document.get("freshness_note", "")),
            "checksum": str(document.get("checksum", document["source_id"])),
            "body_text": str(document.get("body_text", "")),
        }
        session.run(
            "MERGE (s:SourceDocument {source_id: $payload.source_id}) "
            "SET s += $payload",
            payload=source_payload,
        )
        session.run(
            "MERGE (f:SourceFragment {fragment_id: $fragment.fragment_id}) "
            "SET f += $fragment "
            "WITH f "
            "MATCH (s:SourceDocument {source_id: $fragment.source_id}) "
            "MERGE (s)-[:HAS_FRAGMENT]->(f)",
            fragment=fragment_payload,
        )


def _write_embedding_batch(
    session,
    *,
    embedder: EmbeddingService,
    profile: EmbeddingProfile,
    item_results: list[tuple[dict[str, Any], dict[str, Any], list[float], str, str, dict[str, Any]]],
) -> int:
    processed = 0
    for document, fragment_payload, raw_vector, backend_name, routing_mode, _item_meta in item_results:
        vector = embedder._normalize([float(value) for value in raw_vector])
        _upsert_node_embedding(
            session,
            label="SourceDocument",
            key_field="source_id",
            key_value=str(document["source_id"]),
            vector=vector,
            profile_id=profile.profile_id,
            backend_name=str(backend_name),
            routing_mode=str(routing_mode),
            model_id=embedder.model_name,
        )
        _upsert_node_embedding(
            session,
            label="SourceFragment",
            key_field="fragment_id",
            key_value=str(fragment_payload["fragment_id"]),
            vector=vector,
            profile_id=profile.profile_id,
            backend_name=str(backend_name),
            routing_mode=str(routing_mode),
            model_id=embedder.model_name,
        )
        processed += 1
    return processed


def load_documents(
    driver,
    documents: list[dict[str, Any]],
    settings,
    progress_every: int = 25,
    embedding_batch_size: int = 1,
    notifier: TelegramProgressNotifier | None = None,
) -> dict[str, Any]:
    embedder = _build_local_passage_embedder(settings)
    profile = embedder.profile
    if profile is None:
        raise RuntimeError("Embedding profile is required for legal preview load")
    with driver.session() as session:
        for query in build_schema_queries():
            session.run(query)
        _upsert_embedding_profile(session, profile)
    total = len(documents)
    last_backend_name = ""
    total_prompt_tokens = 0
    started_at = time.perf_counter()
    progress_samples: deque[tuple[float, int, int]] = deque(maxlen=12)
    all_embedding_texts = [_document_embedding_text(document) for document in documents]
    input_length_stats = _text_length_stats(all_embedding_texts)
    processed = 0
    processed_batches = 0
    batch_elapsed_seconds: list[float] = []
    truncated_events: list[dict[str, Any]] = []
    retried_single_count = 0
    still_truncated_after_single_count = 0
    context_exceeded_count = 0
    split_document_count = 0
    split_chunk_count = 0
    split_source_ids: list[str] = []

    def embed_prefixed_texts(texts: list[str]):
        if embedder.backend_router is None or profile is None:
            raise RuntimeError("Batch embedding requires a configured backend router and profile")
        return embedder.backend_router.embed(
            texts,
            kind=DOCUMENT_KIND,
            routing_mode=LOCAL_ONLY_ROUTING_MODE,
            profile=profile,
        )

    def note_runtime_metadata(result) -> tuple[str, int]:
        nonlocal last_backend_name, total_prompt_tokens
        embedder.last_result_metadata = {
            "backend_name": result.backend_name,
            "routing_mode": result.routing_mode,
            "runtime_metadata": result.runtime_metadata,
        }
        prompt_tokens_delta = 0
        usage = result.runtime_metadata.get("usage", {})
        prompt_tokens = usage.get("prompt_tokens") if isinstance(usage, dict) else None
        if isinstance(prompt_tokens, int):
            total_prompt_tokens += prompt_tokens
            prompt_tokens_delta = prompt_tokens
        last_backend_name = str(result.backend_name)
        return last_backend_name, prompt_tokens_delta

    def fallback_embed_document(document: dict[str, Any]) -> tuple[list[float], str, str, int]:
        nonlocal context_exceeded_count, split_document_count, split_chunk_count, retried_single_count
        source_id = str(document["source_id"])
        single_text = _document_embedding_text(document)
        prefixed_single = f"{embedder.passage_prefix}{single_text}"
        retried_single_count += 1
        try:
            single_result = embed_prefixed_texts([prefixed_single])
            _, prompt_tokens_delta = note_runtime_metadata(single_result)
            single_meta = (single_result.item_metadata or [{}])[0]
            single_truncated = _item_truncated(single_meta)
            if single_truncated != 0:
                truncated_events.append(
                    {
                        "source_id": source_id,
                        "stage": "single",
                        "truncated": single_truncated,
                        "action": "split_needed",
                    }
                )
            return (
                [float(value) for value in single_result.embeddings[0]],
                single_result.backend_name,
                single_result.routing_mode,
                prompt_tokens_delta,
            )
        except RuntimeError as single_exc:
            if not _is_context_exceeded_error(single_exc):
                raise
            context_exceeded_count += 1
            requested_tokens, context_tokens = _context_exceeded_details(single_exc)
            body_text = str(document.get("body_text", "")).strip()
            body_chunks = _split_body_text_for_context(
                body_text,
                requested_tokens=requested_tokens,
                context_tokens=context_tokens,
            )
            header = _document_embedding_header(document)
            chunk_texts = ["\n".join(part for part in [header, chunk] if part) for chunk in body_chunks]
            chunk_vectors: list[list[float]] = []
            chunk_weights: list[int] = []
            chunk_backend_name = "unknown"
            chunk_routing_mode = LOCAL_ONLY_ROUTING_MODE
            chunk_prompt_tokens = 0
            for chunk_text in chunk_texts:
                chunk_result = embed_prefixed_texts([f"{embedder.passage_prefix}{chunk_text}"])
                chunk_backend_name, chunk_tokens_delta = note_runtime_metadata(chunk_result)
                chunk_routing_mode = chunk_result.routing_mode
                chunk_prompt_tokens += chunk_tokens_delta
                chunk_vectors.append([float(value) for value in chunk_result.embeddings[0]])
                chunk_weights.append(max(len(chunk_text.split()), 1))
            split_document_count += 1
            split_chunk_count += len(chunk_texts)
            if source_id not in split_source_ids:
                split_source_ids.append(source_id)
            return (
                _weighted_average_embeddings(chunk_vectors, chunk_weights),
                chunk_backend_name,
                chunk_routing_mode,
                chunk_prompt_tokens,
            )

    def build_run_report(status: str, error: str = "") -> dict[str, Any]:
        elapsed_seconds = max(time.perf_counter() - started_at, 1e-9)
        return {
            "mode": "load",
            "status": status,
            "write_semantics": "upsert",
            "idempotent_source_layer": True,
            "embedding_profile_id": profile.profile_id,
            "embedding_dimension": profile.dim,
            "effective_embedding_backend": last_backend_name or "unknown",
            "embedding_batch_size": embedding_batch_size,
            "input_length_stats": input_length_stats,
            "prompt_token_count": total_prompt_tokens,
            "elapsed_seconds": round(elapsed_seconds, 3),
            "average_docs_per_second": round(processed / elapsed_seconds, 3),
            "average_embeddings_per_second": round(processed / elapsed_seconds, 3),
            "average_tokens_per_second": (
                round(total_prompt_tokens / elapsed_seconds, 3) if total_prompt_tokens > 0 else None
            ),
            "batch_count": len(batch_elapsed_seconds),
            "median_batch_elapsed_seconds": (
                round(float(median(batch_elapsed_seconds)), 3) if batch_elapsed_seconds else None
            ),
            "max_batch_elapsed_seconds": (
                round(max(batch_elapsed_seconds), 3) if batch_elapsed_seconds else None
            ),
            "truncated_count": len(truncated_events),
            "retried_single_count": retried_single_count,
            "still_truncated_after_single_count": still_truncated_after_single_count,
            "truncated_source_ids_sample": [event["source_id"] for event in truncated_events[:10]],
            "context_exceeded_count": context_exceeded_count,
            "split_document_count": split_document_count,
            "split_chunk_count": split_chunk_count,
            "split_source_ids_sample": split_source_ids[:10],
            "processed_source_document_count": processed,
            "processed_source_fragment_count": processed,
            "embedded_source_document_count": processed,
            "embedded_source_fragment_count": processed,
            "source_document_count": total,
            "source_fragment_count": total,
            "by_law": _law_progress_summary(documents[:processed]),
            "error": error,
        }

    if progress_every > 0:
        initial_line = _render_status_line(0, total, started_at=started_at, prompt_tokens=0)
        print(
            f"[load_legal_preview] {initial_line}",
            file=sys.stderr,
            end="\r",
            flush=True,
        )
        if notifier is not None:
            notifier.start(_telegram_status_text("Legal preview load started", initial_line))
    try:
        for batch in _chunked(documents, embedding_batch_size):
            batch_started_at = time.perf_counter()
            payloads = [(document, _fragment_payload(document)) for document in batch]
            batch_texts = [_document_embedding_text(document) for document, _ in payloads]
            prefixed_texts = [f"{embedder.passage_prefix}{text}" for text in batch_texts]
            batch_prompt_tokens_delta = 0
            item_results: list[tuple[dict[str, Any], dict[str, Any], list[float], str, str, dict[str, Any]]] = []
            try:
                batch_result = embed_prefixed_texts(prefixed_texts)
                _, batch_prompt_tokens_delta = note_runtime_metadata(batch_result)
                item_metadata = batch_result.item_metadata or [{} for _ in batch_result.embeddings]
                for (document, fragment_payload), raw_vector, item_meta in zip(
                    payloads, batch_result.embeddings, item_metadata, strict=True
                ):
                    item_results.append(
                        (
                            document,
                            fragment_payload,
                            [float(value) for value in raw_vector],
                            batch_result.backend_name,
                            str(batch_result.routing_mode),
                            item_meta,
                        )
                    )
            except RuntimeError as batch_exc:
                if not _is_context_exceeded_error(batch_exc):
                    raise
                context_exceeded_count += 1
                for document, fragment_payload in payloads:
                    vector, backend_name, routing_mode, fallback_tokens = fallback_embed_document(document)
                    batch_prompt_tokens_delta += fallback_tokens
                    item_results.append((document, fragment_payload, vector, backend_name, routing_mode, {}))
            for document, fragment_payload, raw_vector, backend_name, routing_mode, item_meta in item_results:
                vector = embedder._normalize([float(value) for value in raw_vector])
                assert_local_only_metadata(
                    {
                        "backend_name": backend_name,
                        "routing_mode": routing_mode,
                        "runtime_metadata": embedder.last_result_metadata.get("runtime_metadata", {}),
                    }
                )
                truncated_value = _item_truncated(item_meta)
                if truncated_value != 0:
                    truncated_events.append(
                        {
                            "source_id": str(document["source_id"]),
                            "stage": "batch",
                            "truncated": truncated_value,
                        }
                    )
                    vector, backend_name, routing_mode, fallback_tokens = fallback_embed_document(document)
                    batch_prompt_tokens_delta += fallback_tokens
                    vector = embedder._normalize(vector)
                    single_meta = (embedder.last_result_metadata.get("runtime_metadata", {}).get("items", [{}]) or [{}])[0]
                    single_truncated = _item_truncated(single_meta)
                    if single_truncated != 0:
                        still_truncated_after_single_count += 1
            with driver.session() as write_session:
                _write_source_batch(write_session, payloads)
                processed += _write_embedding_batch(
                    write_session,
                    embedder=embedder,
                    profile=profile,
                    item_results=item_results,
                )
            batch_elapsed_seconds.append(max(time.perf_counter() - batch_started_at, 1e-9))
            processed_batches += 1
            progress_samples.append((batch_started_at, processed - len(payloads), 0))
            progress_samples.append((time.perf_counter(), processed, batch_prompt_tokens_delta))
            if progress_every > 0 and (
                processed_batches % progress_every == 0 or processed == total
            ):
                window_docs_per_second = None
                window_token_per_second = None
                if len(progress_samples) >= 2:
                    first_ts, first_index, _ = progress_samples[0]
                    last_ts, last_index, _ = progress_samples[-1]
                    window_elapsed = max(last_ts - first_ts, 1e-9)
                    window_docs = last_index - first_index
                    window_tokens = sum(sample[2] for sample in list(progress_samples)[1:])
                    if window_docs > 0:
                        window_docs_per_second = window_docs / window_elapsed
                    if window_tokens > 0:
                        window_token_per_second = window_tokens / window_elapsed
                line = _render_status_line(
                    processed,
                    total,
                    started_at=started_at,
                    window_docs_per_second=window_docs_per_second,
                    window_token_per_second=window_token_per_second,
                    prompt_tokens=total_prompt_tokens if total_prompt_tokens > 0 else None,
                )
                end = "\n" if processed == total else "\r"
                print(f"[load_legal_preview] {line}", file=sys.stderr, end=end, flush=True)
                if notifier is not None:
                    notifier.update(_telegram_status_text("Legal preview load running", line))
        return build_run_report("succeeded")
    except Exception as exc:
        raise LoadPreviewRunError(str(exc), build_run_report("failed", str(exc))) from exc


def verify_documents(
    session,
    law_codes: list[str],
    preview_ranges: dict[str, dict[str, str]] | None = None,
) -> list[dict[str, Any]]:
    rows = session.run(
        """
        MATCH (s:SourceDocument)
        WHERE s.law_code IN $law_codes
        OPTIONAL MATCH (s)-[:HAS_FRAGMENT]->(f:SourceFragment)
        RETURN s.law_code AS law_code,
               count(DISTINCT s) AS source_document_count,
               count(DISTINCT f) AS source_fragment_count,
               count(DISTINCT CASE WHEN s.embedding_profile_id IS NOT NULL THEN s END)
                 AS embedded_source_document_count,
               count(DISTINCT CASE WHEN f.embedding_profile_id IS NOT NULL THEN f END)
                 AS embedded_source_fragment_count
        ORDER BY law_code
        """,
        law_codes=law_codes,
    )
    verification: list[dict[str, Any]] = []
    preview_ranges = preview_ranges or {}
    for row in rows:
        item = dict(row)
        range_info = preview_ranges.get(str(item["law_code"]), {})
        item.update(range_info)
        verification.append(item)
    return verification


def verify_embedding_metadata(session, source_ids: list[str]) -> dict[str, Any]:
    row = session.run(
        """
        MATCH (s:SourceDocument)
        WHERE s.source_id IN $source_ids
        OPTIONAL MATCH (f:SourceFragment)
        WHERE f.source_id IN $source_ids
        RETURN collect(DISTINCT s.embedding_profile_id) AS document_profile_ids,
               collect(DISTINCT f.embedding_profile_id) AS fragment_profile_ids,
               collect(DISTINCT size(s.embedding_v1)) AS document_dimensions,
               collect(DISTINCT size(f.embedding_v1)) AS fragment_dimensions,
               collect(DISTINCT s.embedding_backend_used) AS document_backends,
               collect(DISTINCT f.embedding_backend_used) AS fragment_backends
        """,
        source_ids=source_ids,
    ).single()
    if row is None:
        return {}
    document_profile_ids = sorted(
        profile_id for profile_id in row["document_profile_ids"] if profile_id
    )
    fragment_profile_ids = sorted(
        profile_id for profile_id in row["fragment_profile_ids"] if profile_id
    )
    document_dimensions = sorted(
        int(value) for value in row["document_dimensions"] if isinstance(value, (int, float))
    )
    fragment_dimensions = sorted(
        int(value) for value in row["fragment_dimensions"] if isinstance(value, (int, float))
    )
    document_backends = sorted(backend for backend in row["document_backends"] if backend)
    fragment_backends = sorted(backend for backend in row["fragment_backends"] if backend)
    return {
        "document_profile_ids": document_profile_ids,
        "fragment_profile_ids": fragment_profile_ids,
        "document_dimensions": document_dimensions,
        "fragment_dimensions": fragment_dimensions,
        "document_backends": document_backends,
        "fragment_backends": fragment_backends,
    }


def delete_documents(session, source_ids: list[str]) -> dict[str, int]:
    fragment_result = session.run(
        """
        MATCH (f:SourceFragment)
        WHERE f.source_id IN $source_ids
        WITH count(f) AS count
        DETACH DELETE f
        RETURN count
        """,
        source_ids=source_ids,
    ).single()
    source_result = session.run(
        """
        MATCH (s:SourceDocument)
        WHERE s.source_id IN $source_ids
        WITH count(s) AS count
        DETACH DELETE s
        RETURN count
        """,
        source_ids=source_ids,
    ).single()
    return {
        "mode": "delete",
        "deleted_source_fragments": int(fragment_result["count"]) if fragment_result else 0,
        "deleted_source_documents": int(source_result["count"]) if source_result else 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load, verify, or delete legal preview corpus in Neo4j")
    parser.add_argument(
        "--preview",
        default="data/import_preview/legal_xml_import_preview.json",
        help="Path to normalized legal preview JSON",
    )
    parser.add_argument(
        "--mode",
        choices=("load", "verify", "delete"),
        required=True,
        help="Operation to perform",
    )
    parser.add_argument(
        "--law-code",
        action="append",
        dest="law_codes",
        default=[],
        help="Optional law code filter, repeatable",
    )
    parser.add_argument(
        "--progress-every",
        type=int,
        default=25,
        help="Emit load progress every N documents; set 0 to disable",
    )
    parser.add_argument(
        "--embedding-batch-size",
        type=int,
        default=1,
        help="Number of documents to embed per local inference request",
    )
    args = parser.parse_args(argv)

    if GraphDatabase is None:
        raise SystemExit("neo4j driver is not installed. Install project dependencies first.")

    settings = load_settings()
    notifier = build_progress_notifier(settings)
    preflight = run_service_preflight(
        settings,
        require_neo4j=True,
        require_local_embeddings=args.mode == "load",
    )
    print_service_preflight(preflight)
    if not preflight["ok"]:
        raise SystemExit("Service preflight failed; aborting operation before graph writes.")
    payload = load_preview_payload(args.preview)
    selected_codes = set(args.law_codes) if args.law_codes else None
    documents = select_documents(payload, selected_codes)
    if not documents:
        raise SystemExit("No documents matched the selected preview corpus or law codes.")

    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
    )
    try:
        if args.mode == "load":
            try:
                result = load_documents(
                    driver,
                    documents,
                    settings,
                    progress_every=args.progress_every,
                    embedding_batch_size=args.embedding_batch_size,
                    notifier=notifier,
                )
            except LoadPreviewRunError as exc:
                result = dict(exc.report)
                result["selected_law_codes"] = sorted(
                    {str(document["law_code"]) for document in documents}
                )
                result["preview_path"] = args.preview
                result["report_saved_to"] = _save_load_report(result)
                notifier.finish(_telegram_summary_text(result))
                print(json.dumps(result, ensure_ascii=False, indent=2))
                raise SystemExit(
                    "Legal preview load failed; partial report was saved for comparison."
                ) from exc
            result["selected_law_codes"] = sorted(
                {str(document["law_code"]) for document in documents}
            )
            result["preview_path"] = args.preview
            result["report_saved_to"] = _save_load_report(result)
            notifier.finish(_telegram_summary_text(result))
        else:
            with driver.session() as session:
                if args.mode == "verify":
                    law_codes = sorted({str(document["law_code"]) for document in documents})
                    preview_ranges = _preview_section_ranges(documents)
                    source_ids = [str(document["source_id"]) for document in documents]
                    result = {
                        "mode": "verify",
                        "selected_law_codes": law_codes,
                        "verification": verify_documents(session, law_codes, preview_ranges),
                        "embedding_verification": verify_embedding_metadata(session, source_ids),
                    }
                else:
                    source_ids = [str(document["source_id"]) for document in documents]
                    result = delete_documents(session, source_ids)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        driver.close()


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())
