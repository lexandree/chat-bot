from bot.main import build_application, run_legal_semantic_validation_cycle


def test_semantic_validation_cycle_uses_proposition_candidates_and_validation_fixture():
    app = build_application()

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

    result = run_legal_semantic_validation_cycle(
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
        extractor=extractor,
        fixture_path="tests/fixtures/legal_extraction_validation_cases.json",
    )
    assert result["extraction"]["run"]["run_mode"] == "semantic_enriched"
    assert result["validation"]["mode"] == "semantic_enriched"
    assert result["validation"]["result_count"] == 3
