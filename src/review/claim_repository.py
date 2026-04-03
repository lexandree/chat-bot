"""Repository for reviewable observation claims."""

from __future__ import annotations


class ClaimRepository:
    def __init__(self) -> None:
        self._claims: dict[str, dict[str, object]] = {}
        self._candidate_entities: dict[str, dict[str, object]] = {}
        self._candidate_claims: dict[str, dict[str, object]] = {}

    def save(self, claim: dict[str, object]) -> dict[str, object]:
        self._claims[str(claim["claim_id"])] = claim
        return claim

    def get(self, claim_id: str) -> dict[str, object] | None:
        return self._claims.get(claim_id)

    def save_candidate_entity(self, entity: dict[str, object]) -> dict[str, object]:
        self._candidate_entities[str(entity["candidate_entity_id"])] = entity
        return entity

    def save_candidate_claim(self, claim: dict[str, object]) -> dict[str, object]:
        self._candidate_claims[str(claim["candidate_claim_id"])] = claim
        return claim

    def get_candidate_claim(self, candidate_claim_id: str) -> dict[str, object] | None:
        return self._candidate_claims.get(candidate_claim_id)

    def list_candidate_claims(self) -> list[dict[str, object]]:
        return list(self._candidate_claims.values())
