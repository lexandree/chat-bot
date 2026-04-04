from ingestion.legal_proposition_extractor import build_proposition_prompt, parse_proposition_output


def test_proposition_prompt_mentions_required_output_fields():
    prompt = build_proposition_prompt(
        fragment={"fragment_id": "frag-1", "text": "Ein Aufenthaltstitel ist erforderlich."},
        section={"law_code": "AufenthG", "section_ref": "§ 4"},
        prompt_or_policy_version="legal-prop-v1",
    )
    assert "proposition_text" in prompt
    assert "supporting_source_citations" in prompt
    assert "structural_parent_references" in prompt


def test_parse_proposition_output_accepts_minimum_contract():
    result = parse_proposition_output(
        {
            "propositions": [
                {
                    "proposition_text": "A residence title is required.",
                    "proposition_type": "requirement",
                    "supporting_source_citations": ["§ 4 AufenthG"],
                    "structural_parent_references": ["AufenthG:§ 4"],
                }
            ]
        }
    )
    assert result[0]["proposition_type"] == "requirement"
    assert result[0]["structural_parent_references"] == ["AufenthG:§ 4"]


def test_parse_proposition_output_rejects_missing_required_fields():
    try:
        parse_proposition_output(
            [
                {
                    "proposition_type": "requirement",
                    "supporting_source_citations": ["§ 4 AufenthG"],
                    "structural_parent_references": ["AufenthG:§ 4"],
                }
            ]
        )
    except ValueError as exc:
        assert "proposition_text" in str(exc)
    else:
        raise AssertionError("Expected missing field to raise")
