from pathlib import Path

from app.settings import AppSettings
from ingestion.legal_extraction_service import run_legal_extraction
from ingestion.reindex_state_store import FileReindexStateStore


def test_operator_managed_runtime_can_resume_from_saved_state(tmp_path: Path):
    store = FileReindexStateStore(str(tmp_path / "legal-extraction-state.json"))
    settings = AppSettings()
    fragments = [
        {
            "fragment_id": "AufenthG:§ 4:1",
            "section_id": "AufenthG:§ 4",
            "ordinal": 1,
            "text": "Ein Aufenthaltstitel ist erforderlich.",
        },
        {
            "fragment_id": "AufenthG:§ 5:1",
            "section_id": "AufenthG:§ 5",
            "ordinal": 1,
            "text": "Allgemeine Voraussetzungen gelten.",
        },
    ]
    sections_by_id = {
        "AufenthG:§ 4": {
            "section_id": "AufenthG:§ 4",
            "law_code": "AufenthG",
            "section_ref": "§ 4",
            "body_text": "Ein Aufenthaltstitel ist erforderlich.",
        },
        "AufenthG:§ 5": {
            "section_id": "AufenthG:§ 5",
            "law_code": "AufenthG",
            "section_ref": "§ 5",
            "body_text": "Allgemeine Voraussetzungen gelten.",
        },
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

    first = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="notebook-runtime",
        runtime_contour="operator_managed",
        settings=settings,
        max_items=1,
        state_store=store,
    )
    saved = store.load_legal_extraction_run()
    assert first["run"]["processed_count"] == 1
    assert saved is not None
    assert saved.run.resume_cursor == 1

    second = run_legal_extraction(
        fragments,
        sections_by_id=sections_by_id,
        extractor=extractor,
        run_name="notebook-runtime",
        runtime_contour="operator_managed",
        settings=settings,
        max_items=2,
        resume_state=saved,
        state_store=store,
    )
    assert second["run"]["processed_count"] == 2
    assert store.load_legal_extraction_run().run.resume_cursor == 2

