from app.settings import load_settings


def test_legal_embedding_contract_defaults_remain_compatible_with_003():
    settings = load_settings()
    assert settings.embedding_vector_dimensions == 1024
    assert settings.embedding_normalized is True
    assert settings.graph_write_routing_mode == "local_only"
    assert settings.interactive_routing_mode == "prefer_local_with_api_failover"
