from evaluation.load_cases import load_legal_validation_set
from graph.neo4j_client import Neo4jClient
from graph.schema import bootstrap_schema


def test_legal_validation_fixture_loads_and_schema_bootstraps():
    client = Neo4jClient("bolt://localhost:7687", "neo4j", "test")
    assert bootstrap_schema(client, 1024) > 0
    payload = load_legal_validation_set("tests/fixtures/legal_extraction_validation_cases.json")
    assert payload["validation_set_id"] == "legal-structural-set-v1"
