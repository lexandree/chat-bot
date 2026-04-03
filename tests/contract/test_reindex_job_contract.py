import tempfile
from pathlib import Path

from ingestion.chat_observation_ingestion import extract_legal_candidates
from ingestion.document_ingestion import ingest_document
from ingestion.reindex_cli import run_reindex_job


def _items():
    return [
        {"id": "a", "embedding_v1": [0.1, 0.1], "embedding_profile_id": "old"},
        {"id": "b", "embedding_v1": [0.2, 0.2], "embedding_profile_id": "target"},
        {"id": "c", "embedding_v1": [], "embedding_profile_id": ""},
    ]


def test_reindex_dry_run_reports_selection_without_updates():
    result = run_reindex_job(_items(), target_profile_id="target", expected_dim=2, dry_run=True)
    assert result["planning"]["dry_run"] is True
    assert result["summary"]["updated_count"] == 0


def test_reindex_rejects_non_local_backend():
    try:
        from ingestion.reindex_service import execute_reindex

        execute_reindex(_items(), target_profile_id="target", expected_dim=2, backend_name="jina_api")
    except RuntimeError as exc:
        assert "local-only" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected non-local backend to fail")


def test_legal_candidate_output_preserves_grounding_shape():
    with tempfile.TemporaryDirectory() as tmp_dir:
        path = Path(tmp_dir) / "law.md"
        path.write_text(
            "Residence permits require documented identity.\n\nShort.",
            encoding="utf-8",
        )
        bundle = ingest_document(str(path))
    candidates = extract_legal_candidates(bundle, run_id="run-1")
    assert len(candidates["entities"]) == 1
    assert len(candidates["claims"]) == 1
    assert candidates["claims"][0]["grounding_fragment_ids"]
    assert candidates["claims"][0]["review_state"] == "pending"
