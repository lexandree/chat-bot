"""Progress summaries for local bulk reindex runs."""

from __future__ import annotations

from ingestion.reindex_state import EnrichmentExecutionState, ReindexExecutionState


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


def build_enrichment_summary(state: EnrichmentExecutionState) -> dict[str, object]:
    return {
        "run_id": state.run.run_id,
        "run_name": state.run.run_name,
        "runtime_contour": state.run.runtime_contour,
        "effective_llm_backend": state.run.effective_llm_backend,
        "effective_embedding_backend": state.run.effective_embedding_backend,
        "llm_model_id": state.run.llm_model_id,
        "embedding_model_id": state.run.embedding_model_id,
        "processed_count": state.run.processed_count,
        "skipped_count": state.run.skipped_count,
        "failed_count": state.run.failed_count,
        "resume_cursor": state.run.resume_cursor,
        "status": state.run.status,
        "mode": state.run.mode,
        "extraction_policy_version": state.run.extraction_policy_version,
    }
