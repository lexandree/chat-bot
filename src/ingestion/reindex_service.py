"""Execution helpers for local-only reindex jobs."""

from __future__ import annotations

from datetime import datetime, UTC

from app.settings import AppSettings, load_settings
from ingestion.reindex_planner import plan_reindex
from ingestion.reindex_reporting import build_enrichment_summary, build_reindex_summary
from ingestion.reindex_state import (
    EnrichmentExecutionState,
    EnrichmentRunItemState,
    EnrichmentRunRecord,
    ReindexExecutionState,
    ReindexItemState,
    ReindexJob,
)
from orchestration.answer_service import (
    resolve_runtime_backend_metadata,
    resolve_runtime_contour,
)


def execute_reindex(
    items: list[dict[str, object]],
    *,
    target_profile_id: str,
    expected_dim: int,
    backend_name: str = "llama_server_local",
    force_rewrite: bool = False,
    dry_run: bool = False,
    resume_state: ReindexExecutionState | None = None,
) -> dict[str, object]:
    if backend_name != "llama_server_local":
        raise RuntimeError("Reindex is local-only and cannot use hosted API")
    planning = plan_reindex(
        items,
        target_profile_id=target_profile_id,
        expected_dim=expected_dim,
        force_rewrite=force_rewrite,
        dry_run=dry_run,
    )
    selected = planning["selected_items"]
    state = resume_state or ReindexExecutionState(
        job=ReindexJob(
            job_id="reindex-job",
            target_profile_id=target_profile_id,
            backend_name=backend_name,
            status="running",
        ),
        items=[],
    )
    if dry_run:
        state.job.status = "planned"
        state.job.skipped_count = planning["summary"]["current"]
        return {"planning": planning, "state": state, "summary": build_reindex_summary(state)}
    start_index = state.job.resume_cursor
    for item in selected[start_index:]:
        state.job.processed_count += 1
        if item.get("embedding_profile_id") == target_profile_id and not force_rewrite:
            state.job.skipped_count += 1
            state.items.append(ReindexItemState(entity_id=str(item.get("id", "unknown")), state="skipped"))
            continue
        state.job.updated_count += 1
        state.items.append(ReindexItemState(entity_id=str(item.get("id", "unknown")), state="completed"))
        state.job.resume_cursor += 1
    state.job.status = "completed"
    return {"planning": planning, "state": state, "summary": build_reindex_summary(state)}


def execute_enrichment_run(
    items: list[dict[str, object]],
    *,
    run_name: str,
    source_scope_ref: str,
    question_set_ref: str,
    mode: str,
    extraction_policy_version: str | None = None,
    runtime_contour: str | None = None,
    settings: AppSettings | None = None,
    resume_state: EnrichmentExecutionState | None = None,
) -> dict[str, object]:
    active_settings = settings or load_settings()
    selected_contour = resolve_runtime_contour(runtime_contour, active_settings)
    backend_metadata = resolve_runtime_backend_metadata(selected_contour, active_settings)
    now = datetime.now(UTC).isoformat()
    state = resume_state or EnrichmentExecutionState(
        run=EnrichmentRunRecord(
            run_id=f"{run_name}:{selected_contour}",
            run_name=run_name,
            runtime_contour=selected_contour,
            source_scope_ref=source_scope_ref,
            extraction_policy_version=extraction_policy_version
            or active_settings.bulk_extraction_policy_version,
            question_set_ref=question_set_ref,
            mode=mode,
            status="running",
            created_at=now,
            updated_at=now,
            **{
                key: value
                for key, value in backend_metadata.items()
                if key != "runtime_contour"
            },
        ),
        items=[],
    )
    state.run.status = "running"
    state.run.updated_at = now
    start_index = state.run.resume_cursor
    for item in items[start_index:]:
        source_id = str(item.get("source_id", item.get("id", "unknown")))
        if item.get("state") == "completed":
            state.run.skipped_count += 1
            state.items.append(EnrichmentRunItemState(source_id=source_id, state="skipped"))
            state.run.resume_cursor += 1
            continue
        if item.get("state") == "failed":
            state.run.failed_count += 1
            state.items.append(
                EnrichmentRunItemState(
                    source_id=source_id,
                    state="failed",
                    last_error=str(item.get("last_error", "failed item")),
                )
            )
            state.run.resume_cursor += 1
            continue
        state.run.processed_count += 1
        state.items.append(EnrichmentRunItemState(source_id=source_id, state="completed"))
        state.run.resume_cursor += 1
    state.run.status = "completed"
    state.run.updated_at = datetime.now(UTC).isoformat()
    return {"state": state, "summary": build_enrichment_summary(state)}
