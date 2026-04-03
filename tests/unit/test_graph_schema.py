from graph.neo4j_client import Neo4jClient
from graph.schema import bootstrap_schema, build_schema_queries


def test_build_schema_queries_contains_vector_index():
    queries = build_schema_queries(1024)
    assert sum("VECTOR INDEX" in query for query in queries) >= 4
    assert any("`vector.dimensions`: 1024" in query for query in queries)
    assert any("SourceDocument" in query for query in queries)
    assert any("SourceFragment" in query for query in queries)
    assert any("ValidationQuestionSet" in query for query in queries)


def test_bootstrap_schema_executes_all_queries():
    client = Neo4jClient("bolt://localhost:7687", "neo4j", "test")
    executed = bootstrap_schema(client, 1024)
    assert executed == len(build_schema_queries(1024))
    assert len(client.executed_queries) == executed
