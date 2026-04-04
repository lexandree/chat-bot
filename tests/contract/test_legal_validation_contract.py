from evaluation.load_cases import load_legal_validation_set


def test_legal_validation_contract_fixture_has_required_fields():
    payload = load_legal_validation_set("tests/fixtures/legal_extraction_validation_cases.json")
    assert payload["validation_set_id"]
    assert payload["cases"]
    first = payload["cases"][0]
    assert first["case_id"]
    assert first["prompt_text"]
    assert "expected_support_refs" in first
    assert "expected_outcome" in first
