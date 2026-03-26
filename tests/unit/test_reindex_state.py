from ingestion.reindex_reporting import build_reindex_summary
from ingestion.reindex_state import ReindexExecutionState, ReindexJob, ReindexItemState


def test_reindex_state_summary_uses_job_counts():
    state = ReindexExecutionState(
        job=ReindexJob(
            job_id="job-1",
            target_profile_id="target",
            backend_name="llama_server_local",
            status="running",
            processed_count=3,
            updated_count=2,
            skipped_count=1,
            failed_count=0,
        ),
        items=[ReindexItemState(entity_id="a", state="completed")],
    )
    summary = build_reindex_summary(state)
    assert summary["updated_count"] == 2
    assert summary["backend_name"] == "llama_server_local"
