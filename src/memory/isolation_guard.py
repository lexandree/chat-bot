"""Prevent cross-user memory leakage."""

from __future__ import annotations


def ensure_user_isolation(request_user_id: str, memory_entry: dict[str, object] | None) -> bool:
    if memory_entry is None:
        return True
    return memory_entry.get("user_id") == request_user_id

