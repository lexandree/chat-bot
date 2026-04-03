"""Moderator-facing review actions."""

from __future__ import annotations

from review.review_service import (
    apply_candidate_review_decision,
    apply_review_decision,
    build_candidate_review_task,
)


def handle_review_command(claim: dict[str, object], decision: str) -> dict[str, object]:
    if "candidate_claim_id" in claim:
        reviewed = apply_candidate_review_decision(claim, decision)
        return {
            "kind": "candidate_review",
            "decision": reviewed["decision"],
            "review_state": reviewed["review_state"],
        }
    reviewed = apply_review_decision(claim, decision)
    return {"kind": "review", "decision": reviewed["decision"], "trust_state": reviewed["trust_state"]}


def create_candidate_review_command(
    candidate_claim: dict[str, object],
    *,
    assigned_reviewer: str = "moderator",
) -> dict[str, object]:
    task = build_candidate_review_task(candidate_claim, assigned_reviewer=assigned_reviewer)
    return {"kind": "candidate_review_task", **task}
