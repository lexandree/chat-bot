import tempfile
from pathlib import Path

from graph.neo4j_client import Neo4jClient
from ingestion.reindex_state import EnrichmentExecutionState, EnrichmentRunItemState, EnrichmentRunRecord
from ingestion.reindex_state_store import FileReindexStateStore
from graph.schema import bootstrap_schema


def test_storage_bootstrap_uses_client_without_errors():
    client = Neo4jClient("bolt://localhost:7687", "neo4j", "test")
    assert bootstrap_schema(client, 1024) > 0


def test_file_store_persists_enrichment_run_metadata():
    with tempfile.TemporaryDirectory() as tmpdir:
        store = FileReindexStateStore(str(Path(tmpdir) / "enrichment_state.json"))
        state = EnrichmentExecutionState(
            run=EnrichmentRunRecord(
                run_id="run-1",
                run_name="legal-batch",
                runtime_contour="managed_paid",
                source_scope_ref="laws-de-foreigners",
                extraction_policy_version="bulk_v1",
                question_set_ref="legal-set-v1",
                mode="enriched",
                processed_count=2,
                skipped_count=1,
                failed_count=0,
            ),
            items=[EnrichmentRunItemState(source_id="src-1", state="completed")],
        )
        store.save_enrichment_run(state)
        loaded = store.load_enrichment_run()
        assert loaded is not None
        assert loaded.run.run_id == "run-1"
        assert loaded.run.processed_count == 2
        assert loaded.items[0].source_id == "src-1"
