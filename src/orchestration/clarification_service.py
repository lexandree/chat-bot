"""Clarification and uncertainty fallback policy."""

from __future__ import annotations


def needs_clarification(grounding_bundle: dict[str, object]) -> bool:
    return not grounding_bundle.get("citations")


def build_clarification_response() -> dict[str, object]:
    return {
        "kind": "clarification",
        "answer": "I need one more detail to ground the answer safely. What exact benefit, authority, or procedure are you asking about?",
        "citations": [],
    }

