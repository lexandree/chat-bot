from bot.main import build_application, run_legal_validation_cycle


def test_legal_validation_cycle_is_available_through_application_root():
    app = build_application()
    result = run_legal_validation_cycle(
        app,
        [
            {
                "source_id": "AufenthG:§ 4",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 4",
                "title": "Aufenthaltstitel",
                "law_name": "AufenthG",
                "body_text": "Siehe § 4a AufenthG und § 5 AufenthG.",
            },
            {
                "source_id": "AufenthG:§ 4a",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 4a",
                "title": "Ergänzende Regel",
                "law_name": "AufenthG",
                "body_text": "Ergänzende Regelung.",
            },
            {
                "source_id": "AufenthG:§ 5",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 5",
                "title": "Allgemeine Voraussetzungen",
                "law_name": "AufenthG",
                "body_text": "Weitere Voraussetzungen und § 5a AufenthG.",
            },
            {
                "source_id": "AufenthG:§ 5a",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 5a",
                "title": "Ausnahmen",
                "law_name": "AufenthG",
                "body_text": "Ausnahmen von § 5 AufenthG.",
            },
        ],
        "tests/fixtures/legal_extraction_validation_cases.json",
    )
    assert result["validation_set_id"] == "legal-structural-set-v1"
    assert result["result_count"] == 3
