from ingestion.legal_structure_builder import build_structural_legal_graph


def test_structural_baseline_contract_produces_required_shapes():
    documents = [
        {
            "source_id": "AufenthG:§ 4",
            "law_code": "AufenthG",
            "source_type": "law",
            "section_ref": "§ 4",
            "title": "Aufenthaltstitel",
            "law_name": "AufenthG",
            "body_text": "Ein Aufenthaltstitel nach § 5 AufenthG ist erforderlich.",
        },
        {
            "source_id": "AufenthG:§ 5",
            "law_code": "AufenthG",
            "source_type": "law",
            "section_ref": "§ 5",
            "title": "Allgemeine Erteilungsvoraussetzungen",
            "law_name": "AufenthG",
            "body_text": "Allgemeine Voraussetzungen.",
        },
    ]
    graph = build_structural_legal_graph(documents)
    assert graph["legal_acts"]
    assert graph["legal_sections"]
    assert graph["legal_fragments"]
    assert graph["legal_references"]
    assert any(edge["reference_type"] == "CITES" for edge in graph["typed_edges"])
