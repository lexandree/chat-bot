"""Repository for reviewable observation claims."""

from __future__ import annotations


class ClaimRepository:
    def __init__(self) -> None:
        self._claims: dict[str, dict[str, object]] = {}

    def save(self, claim: dict[str, object]) -> dict[str, object]:
        self._claims[str(claim["claim_id"])] = claim
        return claim

    def get(self, claim_id: str) -> dict[str, object] | None:
        return self._claims.get(claim_id)

