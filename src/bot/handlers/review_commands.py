"""Moderator-facing review actions."""

from __future__ import annotations

from review.review_service import apply_review_decision


def handle_review_command(claim: dict[str, object], decision: str) -> dict[str, object]:
    reviewed = apply_review_decision(claim, decision)
    return {"kind": "review", "decision": reviewed["decision"], "trust_state": reviewed["trust_state"]}
