"""Memory-aware wrapper around the answer flow."""

from __future__ import annotations

from memory.memory_policy import can_use_memory
from memory.isolation_guard import ensure_user_isolation
from orchestration.answer_service import synthesize_answer


def attach_memory_context(
    user_id: str,
    memory_entry: dict[str, object] | None,
    grounding_bundle: dict[str, object],
) -> dict[str, object]:
    if can_use_memory(memory_entry) and ensure_user_isolation(user_id, memory_entry):
        grounding_bundle = dict(grounding_bundle)
        grounding_bundle["memory"] = memory_entry["memory_text"]
    return synthesize_answer(grounding_bundle)
