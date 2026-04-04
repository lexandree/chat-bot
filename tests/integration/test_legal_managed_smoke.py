from app.settings import AppSettings
from evaluation.run_benchmark import build_managed_smoke_validation_set
from ingestion.legal_extraction_service import run_legal_extraction


def test_managed_smoke_limits_run_size_and_fixture_size():
    settings = AppSettings(legal_managed_smoke_limit=2)
    fragments = [
        {
            "fragment_id": f"AufenthG:§ {index}:1",
            "section_id": f"AufenthG:§ {index}",
            "ordinal": 1,
            "text": "Norm text.",
        }
        for index in range(1, 6)
    ]
    sections_by_id = {
        f"AufenthG:§ {index}": {
            "section_id": f"AufenthG:§ {index}",
            "law_code": "AufenthG",
            "section_ref": f"§ {index}",
            "body_text": "Norm text.",
        }
        for index in range(1, 6)
    }
    validation_set = {
        "validation_set_id": "fixture-1",
        "cases": [{"case_id": f"c{index}"} for index in range(1, 6)],
    }

    def extractor(**kwargs: object):
        section = kwargs["section"]
        return {
            "propositions": [
                {
                    "proposition_text": f"{section['section_ref']} carries a rule.",
                    "proposition_type": "rule",
                    "supporting_source_citations": [f"{section['section_ref']} AufenthG"],
                    "structural_parent_references": [section["section_id"]],
                }
            ]
        }

    result = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="managed-smoke",
        runtime_contour="managed_paid",
        settings=settings,
    )
    smoke_validation_set = build_managed_smoke_validation_set(validation_set, smoke_limit=settings.legal_managed_smoke_limit)
    assert result["plan"]["planned_limit"] == 2
    assert result["run"]["processed_count"] == 2
    assert len(smoke_validation_set["cases"]) == 2
