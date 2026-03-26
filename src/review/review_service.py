"""Review actions for candidate claims."""

from __future__ import annotations


ALLOWED_DECISIONS = {"approve": "verified", "reject": "rejected", "deprecate": "deprecated"}


def apply_review_decision(claim: dict[str, object], decision: str) -> dict[str, object]:
    if decision not in ALLOWED_DECISIONS:
        raise ValueError(f"Unsupported review decision: {decision}")
    updated = dict(claim)
    updated["trust_state"] = ALLOWED_DECISIONS[decision]
    updated["decision"] = decision
    return updated

