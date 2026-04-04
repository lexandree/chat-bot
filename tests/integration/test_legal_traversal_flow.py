from ingestion.legal_structure_builder import build_structural_legal_graph
from retrieval.legal_traversal import traverse_structural_context


def test_typed_edge_creation_and_traversal_flow():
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
                "body_text": "Weitere Hinweise.",
            },
        ]
    )
    sections_by_id = {section["section_id"]: section for section in graph["legal_sections"]}
    traversed = traverse_structural_context(
        "AufenthG:§ 4",
        sections_by_id=sections_by_id,
        edges=graph["typed_edges"],
    )
    assert [item["section_id"] for item in traversed] == ["AufenthG:§ 5"]
    assert traversed[0]["traversal_relation"] == "CITES"
