import tempfile
from pathlib import Path

from ingestion.reindex_service import execute_reindex
from ingestion.reindex_state import (
    EnrichmentExecutionState,
    EnrichmentRunItemState,
    EnrichmentRunRecord,
    ReindexExecutionState,
    ReindexJob,
)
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


def test_operator_managed_enrichment_resume_persists_backend_metadata():
    from app.settings import AppSettings
    from ingestion.reindex_service import execute_enrichment_run

    initial_state = EnrichmentExecutionState(
        run=EnrichmentRunRecord(
            run_id="run-1",
            run_name="legal-batch",
            runtime_contour="operator_managed",
            source_scope_ref="scope-1",
            extraction_policy_version="bulk_v1",
            question_set_ref="set-1",
            mode="enriched",
            resume_cursor=1,
            effective_llm_backend="operator_remote",
            effective_embedding_backend="llama_server_local",
        ),
        items=[EnrichmentRunItemState(source_id="src-1", state="completed")],
    )
    result = execute_enrichment_run(
        [{"source_id": "src-1"}, {"source_id": "src-2"}],
        run_name="legal-batch",
        source_scope_ref="scope-1",
        question_set_ref="set-1",
        mode="enriched",
        settings=AppSettings(),
        resume_state=initial_state,
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        store = FileReindexStateStore(str(Path(tmp_dir) / "enrichment_state.json"))
        store.save_enrichment_run(result["state"])
        loaded = store.load_enrichment_run()
    assert loaded is not None
    assert loaded.run.runtime_contour == "operator_managed"
    assert loaded.run.effective_embedding_backend == "llama_server_local"
    assert loaded.run.resume_cursor >= 1
