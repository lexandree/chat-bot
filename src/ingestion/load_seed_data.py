"""Load seed graph data from JSON fixtures into Neo4j."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from app.service_preflight import print_service_preflight, run_service_preflight
from app.settings import load_settings
from graph.schema import build_schema_queries
from retrieval.embedding_service import EmbeddingService
from ingestion.verification import assert_embedding_profile, assert_local_only_metadata

try:
    from neo4j import GraphDatabase
except ImportError:  # pragma: no cover - depends on local environment
    GraphDatabase = None


UPSERT_QUERIES = {
    "knowledge_sources": """
        MERGE (n:KnowledgeSource {source_id: $item.source_id})
        SET n += $item
    """,
    "legal_norms": """
        MERGE (n:LegalNorm {norm_id: $item.norm_id})
        SET n += $item
    """,
    "procedures": """
        MERGE (n:Procedure {procedure_id: $item.procedure_id})
        SET n += $item
    """,
    "requirements": """
        MERGE (n:Requirement {requirement_id: $item.requirement_id})
        SET n += $item
    """,
    "benefits": """
        MERGE (n:Benefit {benefit_id: $item.benefit_id})
        SET n += $item
    """,
    "authorities": """
        MERGE (n:Authority {authority_id: $item.authority_id})
        SET n += $item
    """,
    "user_queries": """
        MERGE (n:UserQuery {query_id: $item.query_id})
        SET n += $item
    """,
    "observation_claims": """
        MERGE (n:ObservationClaim {claim_id: $item.claim_id})
        SET n += $item
    """,
}


def _load_fixture(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _apply_schema(session) -> None:
    settings = load_settings()
    for query in build_schema_queries(settings.embedding_vector_dimensions):
        session.run(query)


def _upsert_entities(session, fixture: dict[str, Any]) -> None:
    for key, query in UPSERT_QUERIES.items():
        for item in fixture.get(key, []):
            session.run(query, item=item)


def _prepare_fixture(fixture: dict[str, Any], embedder: EmbeddingService) -> dict[str, Any]:
    prepared = dict(fixture)
    passage_text_fields = {
        "knowledge_sources": ("title",),
        "legal_norms": ("title", "summary"),
        "procedures": ("name", "summary"),
        "requirements": ("name", "description"),
        "benefits": ("name", "description"),
        "authorities": ("name", "location_scope"),
        "observation_claims": ("claim_text",),
    }
    for key, fields in passage_text_fields.items():
        prepared[key] = []
        for item in fixture.get(key, []):
            entity = dict(item)
            if "embedding_v1" not in entity:
                text = " ".join(str(entity.get(field, "")).strip() for field in fields if entity.get(field))
                if text:
                    payload = embedder.encode_passage_with_metadata(text)
                    assert_local_only_metadata(payload)
                    assert_embedding_profile(
                        payload["embedding"],
                        embedder.dimensions,
                        embedder.profile.profile_id if embedder.profile else "local-default",
                    )
                    entity["embedding_v1"] = payload["embedding"]
                else:
                    entity["embedding_v1"] = []
            prepared[key].append(entity)
    prepared["user_queries"] = []
    for item in fixture.get("user_queries", []):
        query_item = dict(item)
        if "embedding_v1" not in query_item:
            payload = embedder.encode_text(
                str(query_item.get("raw_text", "")),
                kind="query",
                routing_mode="local_only",
            )
            assert_local_only_metadata(payload)
            assert_embedding_profile(
                payload["embedding"],
                embedder.dimensions,
                embedder.profile.profile_id if embedder.profile else "local-default",
            )
            query_item["embedding_v1"] = payload["embedding"]
        prepared["user_queries"].append(query_item)
    return prepared


def _apply_relationships(session, fixture: dict[str, Any]) -> None:
    for rel in fixture.get("relationships", []):
        query = (
            f"MATCH (a:{rel['from_label']} {{{rel['from_key']}: $from_value}}) "
            f"MATCH (b:{rel['to_label']} {{{rel['to_key']}: $to_value}}) "
            f"MERGE (a)-[r:{rel['type']}]->(b) "
            "RETURN count(r) AS count"
        )
        session.run(query, from_value=rel["from_value"], to_value=rel["to_value"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Load seed graph data into Neo4j")
    parser.add_argument(
        "--fixture",
        default="tests/fixtures/graph_seed.json",
        help="Path to the JSON fixture file",
    )
    args = parser.parse_args(argv)

    if GraphDatabase is None:
        print("neo4j driver is not installed. Install project dependencies first.", file=sys.stderr)
        return 1

    fixture_path = Path(args.fixture)
    if not fixture_path.exists():
        print(f"Fixture not found: {fixture_path}", file=sys.stderr)
        return 1

    settings = load_settings()
    preflight = run_service_preflight(
        settings,
        require_neo4j=True,
        require_local_embeddings=True,
    )
    print_service_preflight(preflight)
    if not preflight["ok"]:
        print("Service preflight failed; aborting seed load.", file=sys.stderr)
        return 1
    fixture = _load_fixture(fixture_path)
    embedder = EmbeddingService(
        settings.embedding_model,
        dimensions=settings.embedding_vector_dimensions,
        model_path=settings.embedding_model_path,
        normalized=settings.embedding_normalized,
    )
    fixture = _prepare_fixture(fixture, embedder)

    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
    )
    try:
        with driver.session() as session:
            _apply_schema(session)
            _upsert_entities(session, fixture)
            _apply_relationships(session, fixture)
        print(f"Loaded seed data from {fixture_path}")
        return 0
    finally:
        driver.close()


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())
