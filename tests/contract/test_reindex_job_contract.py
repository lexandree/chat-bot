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
