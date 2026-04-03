"""CLI entrypoint for service connectivity preflight."""

from __future__ import annotations

import argparse

from app.service_preflight import print_service_preflight, run_service_preflight
from app.settings import load_settings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check connectivity to required services")
    parser.add_argument("--neo4j", action="store_true", help="Require Neo4j connectivity")
    parser.add_argument(
        "--local-embeddings",
        action="store_true",
        help="Require the local Jina-compatible embedding endpoint",
    )
    args = parser.parse_args(argv)

    settings = load_settings()
    report = run_service_preflight(
        settings,
        require_neo4j=args.neo4j,
        require_local_embeddings=args.local_embeddings,
    )
    print_service_preflight(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())
