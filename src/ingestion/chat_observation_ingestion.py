"""Import reviewable claims from community conversations."""

from __future__ import annotations

from uuid import uuid4


def ingest_observation(text: str, source_reference: str) -> dict[str, object]:
    return {
        "claim_id": str(uuid4()),
        "claim_text": text,
        "claim_type": "community_observation",
        "confidence": 0.5,
        "trust_state": "draft",
        "source_reference": source_reference,
    }


def extract_legal_candidates(
    bundle: dict[str, object],
    *,
    run_id: str,
    review_state: str = "pending",
    minimum_fragment_words: int = 3,
) -> dict[str, list[dict[str, object]]]:
    source = bundle["source"]
    entity = {
        "candidate_entity_id": str(uuid4()),
        "entity_type": "legal_source",
        "canonical_name": source.title,
        "aliases": [],
        "language": source.language,
        "run_id": run_id,
        "review_state": review_state,
        "source_id": source.source_id,
    }
    claims = []
    for fragment in bundle.get("fragments", []):
        word_count = len(fragment.text.split())
        if word_count < minimum_fragment_words:
            continue
        claims.append(
            {
                "candidate_claim_id": str(uuid4()),
                "claim_type": source.source_type,
                "claim_text": fragment.text,
                "normalized_claim_text": fragment.text.lower(),
                "source_confidence": min(1.0, max(0.3, word_count / 20)),
                "run_id": run_id,
                "review_state": review_state,
                "grounding_fragment_ids": [fragment.fragment_id],
                "source_id": source.source_id,
                "candidate_entity_ids": [entity["candidate_entity_id"]],
            }
        )
    return {"entities": [entity], "claims": claims}


def persist_legal_candidates(
    repository,
    candidates: dict[str, list[dict[str, object]]],
) -> dict[str, list[dict[str, object]]]:
    saved_entities = [repository.save_candidate_entity(entity) for entity in candidates["entities"]]
    saved_claims = [repository.save_candidate_claim(claim) for claim in candidates["claims"]]
    return {"entities": saved_entities, "claims": saved_claims}
