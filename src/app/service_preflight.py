"""Service connectivity preflight helpers for CLI workflows."""

from __future__ import annotations

import json
from typing import Any

from retrieval.llama_server_client import LlamaServerClient

try:
    from neo4j import GraphDatabase
except ImportError:  # pragma: no cover - environment dependent
    GraphDatabase = None


def check_neo4j(settings) -> dict[str, Any]:
    report = {
        "service": "neo4j",
        "required": True,
        "ok": False,
        "target": settings.neo4j_uri,
    }
    if GraphDatabase is None:
        report["error"] = "neo4j driver is not installed"
        return report
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
    )
    try:
        with driver.session() as session:
            report["probe_result"] = session.run("RETURN 1 AS ok").single()["ok"]
        report["ok"] = True
        return report
    except Exception as exc:  # pragma: no cover - network dependent
        report["error"] = str(exc)
        return report
    finally:
        driver.close()


def check_local_embeddings(settings) -> dict[str, Any]:
    report = {
        "service": "local_embeddings",
        "required": True,
        "ok": False,
        "target": settings.llama_server_url,
        "model": settings.embedding_model,
    }
    client = LlamaServerClient(settings.llama_server_url, settings.embedding_model)
    try:
        vectors = client.embed(["Document: preflight connection test"])
        runtime_metadata = client.runtime_metadata()
        sanitized_items = []
        for item in runtime_metadata.get("items", []):
            sanitized_items.append(
                {
                    "index": item.get("index"),
                    "object": item.get("object"),
                    "truncated": item.get("truncated", 0),
                }
            )
        report["vector_count"] = len(vectors)
        report["vector_dimensions"] = len(vectors[0]) if vectors else 0
        report["runtime_metadata"] = {
            "base_url": runtime_metadata.get("base_url"),
            "model": runtime_metadata.get("model"),
            "usage": runtime_metadata.get("usage", {}),
            "items": sanitized_items,
        }
        report["ok"] = True
        return report
    except Exception as exc:  # pragma: no cover - network dependent
        report["error"] = str(exc)
        return report


def run_service_preflight(
    settings,
    *,
    require_neo4j: bool = False,
    require_local_embeddings: bool = False,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    if require_neo4j:
        checks.append(check_neo4j(settings))
    if require_local_embeddings:
        checks.append(check_local_embeddings(settings))
    ok = all(check["ok"] for check in checks)
    return {
        "ok": ok,
        "checks": checks,
    }


def print_service_preflight(report: dict[str, Any]) -> None:
    print(json.dumps({"preflight": report}, ensure_ascii=False, indent=2))
