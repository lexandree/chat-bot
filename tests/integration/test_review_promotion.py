import tempfile
from pathlib import Path

from ingestion.chat_observation_ingestion import (
    extract_legal_candidates,
    ingest_observation,
    persist_legal_candidates,
)
from ingestion.document_ingestion import ingest_document
from review.claim_repository import ClaimRepository
from review.review_task_repository import ReviewTaskRepository
from review.review_service import (
    apply_candidate_review_decision,
    apply_review_decision,
    build_candidate_review_task,
    initialize_candidate_review_state,
)


def test_draft_to_verified_promotion_flow():
    repository = ClaimRepository()
    claim = repository.save(ingest_observation("Community says fax is required", "chat:1"))
    reviewed = apply_review_decision(claim, "approve")
    assert reviewed["trust_state"] == "verified"


def test_legal_candidates_are_persisted_in_pending_review_state():
    with tempfile.TemporaryDirectory() as tmp_dir:
        path = Path(tmp_dir) / "guidance.md"
        path.write_text("Applicants must present valid identity documents.", encoding="utf-8")
        bundle = ingest_document(str(path), source_type="official_guidance")
    repository = ClaimRepository()
    candidates = extract_legal_candidates(bundle, run_id="run-1")
    persisted = persist_legal_candidates(repository, candidates)
    assert persisted["claims"][0]["review_state"] == "pending"
    assert repository.get_candidate_claim(persisted["claims"][0]["candidate_claim_id"]) is not None


def test_candidate_review_flow_uses_approved_state_for_trusted_promotion():
    candidate = initialize_candidate_review_state({"candidate_claim_id": "c1"})
    reviewed = apply_candidate_review_decision(candidate, "approve")
    assert reviewed["review_state"] == "approved"


def test_candidate_review_task_is_persisted_for_bulk_claim():
    repository = ReviewTaskRepository()
    task = build_candidate_review_task(
        {"candidate_claim_id": "c1", "run_id": "run-1", "review_state": "pending"},
        assigned_reviewer="mod-1",
    )
    saved = repository.create_candidate_review_task(
        candidate_claim_id=str(task["candidate_claim_id"]),
        run_id=str(task["run_id"]),
        assigned_reviewer=str(task["assigned_reviewer"]),
    )
    assert saved["status"] == "pending"
    assert repository.get(saved["review_task_id"]) is not None
