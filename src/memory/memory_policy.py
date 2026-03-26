"""Guardrails for loading and reusing user memory."""

from __future__ import annotations


def can_use_memory(memory_entry: dict[str, object] | None) -> bool:
    if not memory_entry:
        return False
    return memory_entry.get("compression_state") != "deleted"

