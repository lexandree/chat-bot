import tempfile
from pathlib import Path

from ingestion.document_ingestion import ingest_document
from ingestion.load_seed_data import _prepare_fixture
from retrieval.embedding_service import EmbeddingService


class FakeLocalOnlyEmbedder(EmbeddingService):
    def __init__(self):
        super().__init__("fallback-hash-v1", dimensions=8)

    def encode_passage_with_metadata(self, text: str):
        return {
            "embedding": [0.1] * 8,
            "backend_name": "llama_server_local",
            "routing_mode": "local_only",
            "runtime_metadata": {},
        }

    def encode_text(self, text: str, *, kind: str, routing_mode: str):
        return {
            "embedding": [0.2] * 8,
            "backend_name": "llama_server_local",
            "routing_mode": routing_mode,
            "runtime_metadata": {},
        }


def test_document_ingestion_requires_local_only_backend():
    with tempfile.TemporaryDirectory() as tmp_dir:
        path = Path(tmp_dir) / "doc.md"
        path.write_text("alpha\n\nbeta", encoding="utf-8")
        bundle = ingest_document(str(path), embedder=FakeLocalOnlyEmbedder())
    assert bundle["embedding_backend_used"] == "llama_server_local"
    assert bundle["embedding_routing_mode"] == "local_only"


def test_seed_loading_prepares_user_queries_with_local_only_mode():
    fixture = {"user_queries": [{"query_id": "q1", "raw_text": "hello"}]}
    prepared = _prepare_fixture(fixture, FakeLocalOnlyEmbedder())
    assert len(prepared["user_queries"][0]["embedding_v1"]) == 8
