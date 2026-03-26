"""Membership state changes and cleanup policy."""

from __future__ import annotations


def sync_membership(user_id: str, group_id: int, state: str, repository) -> dict[str, object]:
    if state in {"left", "removed"}:
        repository.delete(user_id)
    return {"user_id": user_id, "group_id": group_id, "membership_state": state}

