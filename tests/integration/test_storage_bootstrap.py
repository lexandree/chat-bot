from graph.neo4j_client import Neo4jClient
from graph.schema import bootstrap_schema


def test_storage_bootstrap_uses_client_without_errors():
    client = Neo4jClient("bolt://localhost:7687", "neo4j", "test")
    assert bootstrap_schema(client, 1024) > 0
