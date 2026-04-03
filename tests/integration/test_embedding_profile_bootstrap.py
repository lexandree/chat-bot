from graph.direct_writer import DirectGraphWriter
from graph.neo4j_client import Neo4jClient
from graph.repositories import build_bulk_enrichment_repositories
from graph.schema import build_schema_queries
from retrieval.embedding_profile import EmbeddingProfile


def test_schema_bootstrap_contains_embedding_profile_constraint():
    queries = build_schema_queries(1024)
    assert any("embedding_profile_id" in query for query in queries)


def test_direct_writer_upserts_profile_and_embedding():
    client = Neo4jClient("bolt://localhost:7687", "neo4j", "test")
    writer = DirectGraphWriter(client)
    profile = EmbeddingProfile(
        profile_id="profile-1",
        provider="jina_local",
        model="jina-q8",
        variant="Q8",
        dim=1024,
        normalized=True,
    )
    writer.upsert_embedding_profile(profile)
    writer.upsert_node_embedding(
        "UserQuery",
        "query_id",
        "q-1",
        [0.1] * 1024,
        "profile-1",
        {"raw_text": "hello"},
    )
    assert len(client.executed_queries) == 2
    assert "EmbeddingProfile" in client.executed_queries[0][0]
    assert "EMBEDDED_WITH" in client.executed_queries[1][0]


def test_bulk_repositories_include_validation_and_run_entities():
    repos = build_bulk_enrichment_repositories(Neo4jClient("bolt://localhost:7687", "neo4j", "test"))
    assert "enrichment_run" in repos
    assert repos["candidate_claim"].label == "CandidateClaim"
    assert repos["validation_question_set"].key_field == "question_set_id"
