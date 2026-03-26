"""In-memory conversation memory repository used by the MVP."""

from __future__ import annotations


class MemoryRepository:
    def __init__(self) -> None:
        self._entries: dict[str, dict[str, object]] = {}

    def save(self, user_id: str, memory_text: str, state: str = "active") -> dict[str, object]:
        entry = {"user_id": user_id, "memory_text": memory_text, "compression_state": state}
        self._entries[user_id] = entry
        return entry

    def get(self, user_id: str) -> dict[str, object] | None:
        return self._entries.get(user_id)

    def delete(self, user_id: str) -> None:
        self._entries.pop(user_id, None)

