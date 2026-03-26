"""Execution helpers for local-only reindex jobs."""

from __future__ import annotations

from ingestion.reindex_planner import plan_reindex
from ingestion.reindex_reporting import build_reindex_summary
from ingestion.reindex_state import ReindexExecutionState, ReindexItemState, ReindexJob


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
