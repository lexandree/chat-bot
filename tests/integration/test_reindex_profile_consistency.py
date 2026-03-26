from ingestion.reindex_service import execute_reindex


def test_local_only_reindex_updates_only_non_current_nodes():
    items = [
        {"id": "a", "embedding_v1": [0.1, 0.1], "embedding_profile_id": "old"},
        {"id": "b", "embedding_v1": [0.2, 0.2], "embedding_profile_id": "target"},
        {"id": "c", "embedding_v1": [], "embedding_profile_id": ""},
    ]
    result = execute_reindex(items, target_profile_id="target", expected_dim=2)
    assert result["summary"]["backend_name"] == "llama_server_local"
    assert result["summary"]["updated_count"] == 2
