"""Simple memory compression helper."""

from __future__ import annotations


def compress_memory(memory_text: str, max_words: int = 12) -> str:
    words = memory_text.split()
    return " ".join(words[:max_words])

