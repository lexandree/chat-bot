import os

from app.settings import load_settings


def test_load_settings_defaults():
    settings = load_settings()
    assert settings.neo4j_uri.startswith("bolt://")
    assert settings.embedding_vector_dimensions == 1024
    assert settings.embedding_normalized is True
    assert settings.enable_embedding_router is False
    assert settings.interactive_routing_mode == "prefer_local_with_api_failover"
    assert settings.graph_write_routing_mode == "local_only"
    assert settings.memory_retention_days == 30


def test_load_settings_rejects_xxs_variant():
    previous = os.environ.get("EMBEDDING_VARIANT")
    os.environ["EMBEDDING_VARIANT"] = "XXS"
    try:
        try:
            load_settings()
        except ValueError as exc:
            assert "XXS" in str(exc)
        else:  # pragma: no cover - defensive
            raise AssertionError("Expected invalid XXS variant to raise")
    finally:
        if previous is None:
            os.environ.pop("EMBEDDING_VARIANT", None)
        else:
            os.environ["EMBEDDING_VARIANT"] = previous
