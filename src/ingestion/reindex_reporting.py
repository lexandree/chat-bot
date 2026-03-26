"""Progress summaries for local bulk reindex runs."""

from __future__ import annotations

from ingestion.reindex_state import ReindexExecutionState


def build_reindex_summary(state: ReindexExecutionState) -> dict[str, object]:
    return {
        "job_id": state.job.job_id,
        "backend_name": state.job.backend_name,
        "target_profile_id": state.job.target_profile_id,
        "processed_count": state.job.processed_count,
        "updated_count": state.job.updated_count,
        "skipped_count": state.job.skipped_count,
        "failed_count": state.job.failed_count,
        "status": state.job.status,
    }
