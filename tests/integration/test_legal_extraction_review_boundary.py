from ingestion.legal_extraction_service import run_legal_extraction
from review.claim_repository import ClaimRepository


def test_invalid_outputs_are_rejected_and_weak_or_duplicate_outputs_are_not_trusted():
    claim_repository = ClaimRepository()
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
    calls = {"count": 0}

    def extractor(**_: object):
        calls["count"] += 1
        if calls["count"] == 1:
            return {"propositions": [{"proposition_type": "requirement"}]}
        return {
            "propositions": [
                {
                    "proposition_text": "A residence title is required.",
                    "proposition_type": "requirement",
                    "supporting_source_citations": [],
                    "structural_parent_references": ["AufenthG:§ 4"],
                },
                {
                    "proposition_text": "A residence title is required.",
                    "proposition_type": "requirement",
                    "supporting_source_citations": ["§ 4 AufenthG"],
                    "structural_parent_references": ["AufenthG:§ 4"],
                },
                {
                    "proposition_text": "A residence title is required.",
                    "proposition_type": "requirement",
                    "supporting_source_citations": ["§ 4 AufenthG"],
                    "structural_parent_references": ["AufenthG:§ 4"],
                },
            ]
        }

    first = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="boundary-invalid",
        claim_repository=claim_repository,
    )
    second = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="boundary-valid",
        claim_repository=claim_repository,
    )
    assert first["rejected_outputs"][0]["reason"] == "invalid_output"
    assert second["candidates"][0]["flag_state"] == "weak_grounding"
    assert second["candidates"][2]["isolation_state"] == "ambiguous_duplicate"
