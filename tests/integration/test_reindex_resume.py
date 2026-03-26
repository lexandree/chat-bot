import tempfile
from pathlib import Path

from ingestion.reindex_service import execute_reindex
from ingestion.reindex_state import ReindexExecutionState, ReindexJob
from ingestion.reindex_state_store import FileReindexStateStore


def test_reindex_resume_persists_and_continues():
    items = [
        {"id": "a", "embedding_v1": [0.1, 0.1], "embedding_profile_id": "old"},
        {"id": "b", "embedding_v1": [0.2, 0.2], "embedding_profile_id": "old"},
    ]
    initial_state = ReindexExecutionState(
        job=ReindexJob(
            job_id="job-1",
            target_profile_id="target",
            backend_name="llama_server_local",
            status="running",
            resume_cursor=1,
        )
    )
    result = execute_reindex(
        items,
        target_profile_id="target",
        expected_dim=2,
        resume_state=initial_state,
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        store = FileReindexStateStore(str(Path(tmp_dir) / "reindex_state.json"))
        store.save(result["state"])
        loaded = store.load()
    assert loaded is not None
    assert loaded.job.resume_cursor >= 1
