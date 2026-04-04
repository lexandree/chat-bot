from ingestion.legal_reference_parser import parse_explicit_legal_references


def test_parse_explicit_legal_references_uses_default_law_code():
    refs = parse_explicit_legal_references(
        "Ein Aufenthaltstitel nach § 4 Abs. 1 ist erforderlich.",
        default_law_code="AufenthG",
    )
    assert len(refs) == 1
    assert refs[0].target_law_code == "AufenthG"
    assert refs[0].target_section_ref == "§ 4"
    assert refs[0].normalized_reference_text == "§ 4 Abs. 1"


def test_parse_explicit_legal_references_reads_explicit_law_code():
    refs = parse_explicit_legal_references("Abweichend von § 5 AsylG gilt dies nicht.")
    assert len(refs) == 1
    assert refs[0].target_law_code == "AsylG"
    assert refs[0].reference_type == "CITES"
