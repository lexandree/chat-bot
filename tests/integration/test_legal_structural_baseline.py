from ingestion.legal_structure_builder import build_structural_legal_graph
from retrieval.legal_reference_resolver import resolve_exact_reference


def test_exact_legal_reference_resolution_prefers_current_version():
    graph = build_structural_legal_graph(
        [
            {
                "source_id": "AufenthG:§ 4",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 4",
                "title": "Aufenthaltstitel",
                "law_name": "AufenthG",
                "body_text": "Siehe § 5 AufenthG.",
            },
            {
                "source_id": "AufenthG:§ 5",
                "law_code": "AufenthG",
                "source_type": "law",
                "section_ref": "§ 5",
                "title": "Allgemeine Voraussetzungen",
                "law_name": "AufenthG",
                "body_text": "Allgemeine Voraussetzungen.",
            },
        ]
    )
    resolved = resolve_exact_reference(graph["legal_sections"], "§ 4 AufenthG")
    assert resolved is not None
    assert resolved["section_id"] == "AufenthG:§ 4"
