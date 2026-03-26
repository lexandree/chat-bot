"""Selection and dry-run logic for profile-aware reindex work."""

from __future__ import annotations

from graph.profile_validation import is_scope_fully_current, summarize_profile_consistency
from graph.reindex_queries import select_reindex_items


def plan_reindex(
    items: list[dict[str, object]],
    *,
    target_profile_id: str,
    expected_dim: int,
    force_rewrite: bool = False,
    dry_run: bool = False,
) -> dict[str, object]:
    selected = select_reindex_items(
        items,
        target_profile_id=target_profile_id,
        expected_dim=expected_dim,
        force_rewrite=force_rewrite,
    )
    summary = summarize_profile_consistency(
        items,
        target_profile_id=target_profile_id,
        expected_dim=expected_dim,
    )
    return {
        "selected_items": selected,
        "summary": summary,
        "dry_run": dry_run,
        "fully_current": is_scope_fully_current(
            items,
            target_profile_id=target_profile_id,
            expected_dim=expected_dim,
        ),
    }
