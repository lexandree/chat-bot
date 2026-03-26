from ingestion.chat_observation_ingestion import ingest_observation
from review.claim_repository import ClaimRepository
from review.review_service import apply_review_decision


def test_draft_to_verified_promotion_flow():
    repository = ClaimRepository()
    claim = repository.save(ingest_observation("Community says fax is required", "chat:1"))
    reviewed = apply_review_decision(claim, "approve")
    assert reviewed["trust_state"] == "verified"

