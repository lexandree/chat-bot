import tempfile
from pathlib import Path

from evaluation.load_cases import load_validation_question_set
from evaluation.run_embedding_benchmark import benchmark_embedding_retrieval
from retrieval.embedding_service import EmbeddingService


def test_embedding_benchmark_reports_retrieval_metrics():
    fixture = {
        "passages": [
            {"passage_id": "p1", "topic": "docs", "language": "de", "text": "Jobcenter Unterlagen und Dokumente"},
            {"passage_id": "p2", "topic": "authority", "language": "de", "text": "Antrag beim Jobcenter abgeben"},
        ],
        "queries": [
            {
                "query_id": "q1",
                "language": "ru",
                "text": "Какие документы нужны для Jobcenter?",
                "expected_topic": "docs",
                "expected_passage_ids": ["p1"],
            }
        ],
    }
    report = benchmark_embedding_retrieval(fixture, EmbeddingService("fallback-hash-v1", dimensions=16))
    assert report["query_count"] == 1
    assert report["passage_count"] == 2
    assert "top1_accuracy" in report
    assert "topk_accuracy" in report
    assert report["results"][0]["query_id"] == "q1"


def test_load_validation_question_set_requires_expected_shape():
    with tempfile.TemporaryDirectory() as tmpdir:
        fixture = Path(tmpdir) / "validation.json"
        fixture.write_text(
            '{"question_set_id":"legal-set-v1","questions":[{"question_id":"q1"}]}',
            encoding="utf-8",
        )
        loaded = load_validation_question_set(str(fixture))
        assert loaded["question_set_id"] == "legal-set-v1"
        assert loaded["questions"][0]["question_id"] == "q1"
