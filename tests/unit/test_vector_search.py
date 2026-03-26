from graph.neo4j_client import Neo4jClient
from retrieval.embedding_service import EmbeddingService
from retrieval.vector_search import search_vectors


class FakeNeo4jClient(Neo4jClient):
    def __init__(self):
        super().__init__("bolt://localhost:7687", "neo4j", "test")

    def query_nodes(self, index_name: str, top_k: int, vector: list[float]):
        samples = {
            "user_query_embedding": [{"text": "query match", "score": 0.9, "labels": ["UserQuery"]}],
            "legal_norm_embedding": [{"text": "norm match", "score": 0.8, "labels": ["LegalNorm"]}],
            "procedure_embedding": [{"text": "procedure match", "score": 0.7, "labels": ["Procedure"]}],
            "knowledge_source_embedding": [{"text": "source match", "score": 0.6, "labels": ["KnowledgeSource"]}],
        }
        return samples.get(index_name, [])


def test_search_vectors_aggregates_multiple_indexes():
    client = FakeNeo4jClient()
    embedder = EmbeddingService("fallback-hash-v1")
    results = search_vectors(client, embedder, "help me", top_k=4)
    assert len(results) == 4
    assert {result["source_index"] for result in results} == {
        "user_query_embedding",
        "legal_norm_embedding",
        "procedure_embedding",
        "knowledge_source_embedding",
    }


def test_embedding_service_uses_jina_retrieval_contract():
    embedder = EmbeddingService("fallback-hash-v1", dimensions=32)
    assert embedder.query_prefix == "Query: "
    assert embedder.passage_prefix == "Document: "
    vector = embedder.encode_query("hello")
    norm = sum(value * value for value in vector) ** 0.5
    assert len(vector) == 32
    assert round(norm, 6) == 1.0
