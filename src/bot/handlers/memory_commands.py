"""Handlers for memory management commands."""

from __future__ import annotations

from memory.compression_service import compress_memory


def handle_compress_command(user_id: str, repository) -> dict[str, object]:
    entry = repository.get(user_id)
    if not entry:
        return {"kind": "memory", "answer": "No stored memory was found for this user."}
    compressed = compress_memory(str(entry["memory_text"]))
    repository.save(user_id, compressed, state="compressed")
    return {"kind": "memory", "answer": "Long-term context has been condensed."}


def handle_delete_command(user_id: str, repository) -> dict[str, object]:
    repository.delete(user_id)
    return {"kind": "memory", "answer": "Retained memory has been deleted."}
