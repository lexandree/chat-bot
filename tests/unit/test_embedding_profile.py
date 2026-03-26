from retrieval.embedding_profile import EmbeddingBackendConfig, EmbeddingProfile


def test_embedding_profile_serializes_expected_fields():
    profile = EmbeddingProfile(
        profile_id="profile-1",
        provider="jina_local",
        model="jina-q8",
        variant="Q8",
        dim=1024,
        normalized=True,
    )
    payload = profile.as_payload()
    assert payload["profile_id"] == "profile-1"
    assert payload["query_prefix"] == "Query: "
    assert payload["document_task"] == "retrieval.passage"


def test_backend_config_rejects_unknown_routing_mode():
    try:
        EmbeddingBackendConfig(
            backend_name="jina_api",
            routing_mode="mystery",
            base_url="http://example.test",
            model_name_or_alias="jina-q8",
        ).validate()
    except ValueError as exc:
        assert "Unsupported routing mode" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected invalid routing mode to raise")
