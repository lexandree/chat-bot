from ingestion.legal_extraction_service import run_legal_extraction
from review.claim_repository import ClaimRepository
from review.review_task_repository import ReviewTaskRepository


def test_grounded_proposition_candidates_are_persisted_with_support_and_review_tasks():
    claim_repository = ClaimRepository()
    review_task_repository = ReviewTaskRepository()
    fragments = [
        {
            "fragment_id": "AufenthG:§ 4:1",
            "section_id": "AufenthG:§ 4",
            "ordinal": 1,
            "text": "Ein Aufenthaltstitel ist erforderlich.",
        }
    ]
    sections_by_id = {
        "AufenthG:§ 4": {
            "section_id": "AufenthG:§ 4",
            "law_code": "AufenthG",
            "section_ref": "§ 4",
            "body_text": "Ein Aufenthaltstitel ist erforderlich.",
        }
    }

    def extractor(**_: object) -> dict[str, object]:
        return {
            "propositions": [
                {
                    "proposition_text": "A residence title is required.",
                    "proposition_type": "requirement",
                    "supporting_source_citations": ["§ 4 AufenthG"],
                    "structural_parent_references": ["AufenthG:§ 4"],
                }
            ]
        }

    result = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="legal-prop-test",
        claim_repository=claim_repository,
        review_task_repository=review_task_repository,
        validation_set_ref="legal-structural-set-v1",
        source_scope_ref="AufenthG",
    )
    assert result["run"]["processed_count"] == 1
    assert len(result["candidates"]) == 1
    assert len(result["supports"]) == 1
    assert result["candidates"][0]["review_state"] == "pending"
    assert claim_repository.get_proposition_candidate(result["candidates"][0]["proposition_candidate_id"]) is not None
    assert review_task_repository.list_tasks()[0]["candidate_type"] == "proposition_candidate"

