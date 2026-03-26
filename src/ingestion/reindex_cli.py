"""Operator-facing wrapper for reindex execution."""

from __future__ import annotations

from ingestion.reindex_service import execute_reindex


def run_reindex_job(
    items: list[dict[str, object]],
    *,
    target_profile_id: str,
    expected_dim: int,
    dry_run: bool = False,
    force_rewrite: bool = False,
) -> dict[str, object]:
    return execute_reindex(
        items,
        target_profile_id=target_profile_id,
        expected_dim=expected_dim,
        dry_run=dry_run,
        force_rewrite=force_rewrite,
    )
