"""Embedding retrieval benchmark for multilingual passage matching."""

from __future__ import annotations

import argparse
import json
from math import sqrt
from pathlib import Path
from time import perf_counter

from app.settings import load_settings
from retrieval.embedding_service import EmbeddingService


def _load_fixture(path: str) -> dict[str, list[dict[str, object]]]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right:
        return 0.0
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = sqrt(sum(a * a for a in left))
    right_norm = sqrt(sum(b * b for b in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0
    return numerator / (left_norm * right_norm)


def benchmark_embedding_retrieval(
    fixture: dict[str, list[dict[str, object]]],
    embedder: EmbeddingService,
    top_k: int = 3,
) -> dict[str, object]:
    passages = fixture.get("passages", [])
    queries = fixture.get("queries", [])

    passage_vectors: dict[str, list[float]] = {}
    passage_topics: dict[str, str] = {}
    passage_languages: dict[str, str] = {}

    passage_start = perf_counter()
    for passage in passages:
        passage_id = str(passage["passage_id"])
        passage_vectors[passage_id] = embedder.encode_passage(str(passage["text"]))
        passage_topics[passage_id] = str(passage.get("topic", ""))
        passage_languages[passage_id] = str(passage.get("language", ""))
    passage_elapsed_ms = round((perf_counter() - passage_start) * 1000, 3)

    results: list[dict[str, object]] = []
    top1_hits = 0
    topk_hits = 0
    cross_language_hits = 0
    query_elapsed_total_ms = 0.0

    for query in queries:
        query_id = str(query["query_id"])
        expected_passage_ids = [str(item) for item in query.get("expected_passage_ids", [])]
        expected_topic = str(query.get("expected_topic", ""))
        query_language = str(query.get("language", ""))

        start = perf_counter()
        query_vector = embedder.encode_query(str(query["text"]))
        query_elapsed_ms = round((perf_counter() - start) * 1000, 3)
        query_elapsed_total_ms += query_elapsed_ms

        ranked = []
        for passage_id, passage_vector in passage_vectors.items():
            ranked.append(
                {
                    "passage_id": passage_id,
                    "topic": passage_topics[passage_id],
                    "language": passage_languages[passage_id],
                    "score": round(_cosine_similarity(query_vector, passage_vector), 6),
                }
            )
        ranked.sort(key=lambda item: item["score"], reverse=True)
        top_matches = ranked[:top_k]
        top_match = top_matches[0] if top_matches else None

        top1_hit = bool(top_match and top_match["passage_id"] in expected_passage_ids)
        topk_hit = any(match["passage_id"] in expected_passage_ids for match in top_matches)
        cross_language_hit = bool(
            topk_hit
            and any(
                match["passage_id"] in expected_passage_ids and match["language"] != query_language
                for match in top_matches
            )
        )

        if top1_hit:
            top1_hits += 1
        if topk_hit:
            topk_hits += 1
        if cross_language_hit:
            cross_language_hits += 1

        results.append(
            {
                "query_id": query_id,
                "query_language": query_language,
                "expected_topic": expected_topic,
                "top1_hit": top1_hit,
                "topk_hit": topk_hit,
                "cross_language_hit": cross_language_hit,
                "query_latency_ms": query_elapsed_ms,
                "top_matches": top_matches,
            }
        )

    total_queries = len(queries) or 1
    return {
        "model_name": embedder.model_name,
        "vector_dimensions": embedder.dimensions,
        "passage_count": len(passages),
        "query_count": len(queries),
        "top_k": top_k,
        "passage_encoding_latency_ms": passage_elapsed_ms,
        "average_query_latency_ms": round(query_elapsed_total_ms / total_queries, 3),
        "top1_accuracy": round(top1_hits / total_queries, 4),
        "topk_accuracy": round(topk_hits / total_queries, 4),
        "cross_language_topk_accuracy": round(cross_language_hits / total_queries, 4),
        "results": results,
    }


def _format_summary(report: dict[str, object]) -> str:
    return (
        f"Model: {report['model_name']}\n"
        f"Vector dimensions: {report['vector_dimensions']}\n"
        f"Queries: {report['query_count']}, Passages: {report['passage_count']}, Top-K: {report['top_k']}\n"
        f"Passage encoding latency (ms): {report['passage_encoding_latency_ms']}\n"
        f"Average query latency (ms): {report['average_query_latency_ms']}\n"
        f"Top-1 accuracy: {report['top1_accuracy']}\n"
        f"Top-{report['top_k']} accuracy: {report['topk_accuracy']}\n"
        f"Cross-language Top-{report['top_k']} accuracy: {report['cross_language_topk_accuracy']}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run multilingual embedding retrieval benchmark")
    parser.add_argument(
        "--fixture",
        default="tests/fixtures/embedding_benchmark_cases.json",
        help="Path to benchmark fixture JSON",
    )
    parser.add_argument("--top-k", type=int, default=3, help="Top-K cutoff for retrieval hits")
    parser.add_argument(
        "--output-json",
        default="",
        help="Optional path to write the full benchmark report as JSON",
    )
    args = parser.parse_args(argv)

    settings = load_settings()
    embedder = EmbeddingService(
        settings.embedding_model,
        dimensions=settings.embedding_vector_dimensions,
        model_path=settings.embedding_model_path,
    )
    fixture = _load_fixture(args.fixture)
    report = benchmark_embedding_retrieval(fixture, embedder, top_k=args.top_k)

    print(_format_summary(report))
    if args.output_json:
        output_path = Path(args.output_json)
        output_path.write_text(json.dumps(report, ensure_ascii=True, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())
