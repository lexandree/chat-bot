"""Trust-state filtering for grounding bundles."""

from __future__ import annotations


def filter_trusted_claims(claims: list[dict[str, object]]) -> list[dict[str, object]]:
    trusted = []
    for claim in claims:
        if claim.get("trust_state") == "verified":
            trusted.append(claim)
            continue
        if claim.get("review_state") == "approved":
            trusted.append(claim)
    return trusted
