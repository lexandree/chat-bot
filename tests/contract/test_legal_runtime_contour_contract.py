from app.settings import AppSettings
from ingestion.legal_extraction_service import run_legal_extraction
from review.claim_repository import ClaimRepository


def test_legal_runtime_contours_share_the_same_candidate_contract():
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
    settings = AppSettings()

    def extractor(**_: object):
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

    operator = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="operator-run",
        runtime_contour="operator_managed",
        settings=settings,
        claim_repository=ClaimRepository(),
    )
    managed = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="managed-run",
        runtime_contour="managed_paid",
        settings=settings,
        claim_repository=ClaimRepository(),
    )
    assert operator["candidates"][0].keys() == managed["candidates"][0].keys()
    assert operator["run"]["runtime_contour"] == "operator_managed"
    assert managed["run"]["runtime_contour"] == "managed_paid"
    assert managed["run"]["effective_llm_backend"] == settings.legal_managed_llm_backend

