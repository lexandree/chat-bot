from retrieval.legal_traversal import TraversalPolicy, traverse_structural_context


def test_traverse_structural_context_stays_bounded_and_typed():
    sections = {
        "A": {"section_id": "A"},
        "B": {"section_id": "B"},
        "C": {"section_id": "C"},
        "D": {"section_id": "D"},
    }
    edges = [
        {"source_section_id": "A", "target_section_id": "B", "reference_type": "CITES"},
        {"source_section_id": "B", "target_section_id": "C", "reference_type": "CITES"},
        {"source_section_id": "A", "target_section_id": "D", "reference_type": "DEFINES"},
    ]
    results = traverse_structural_context("A", sections_by_id=sections, edges=edges)
    assert [node["section_id"] for node in results] == ["B", "D"]
    assert all(node["traversal_depth"] == 1 for node in results)


def test_traverse_structural_context_allows_depth_two_only_for_selected_relations():
    sections = {
        "A": {"section_id": "A"},
        "B": {"section_id": "B"},
        "C": {"section_id": "C"},
    }
    edges = [
        {"source_section_id": "A", "target_section_id": "B", "reference_type": "DEFINES"},
        {"source_section_id": "B", "target_section_id": "C", "reference_type": "REQUIRES"},
    ]
    results = traverse_structural_context(
        "A",
        sections_by_id=sections,
        edges=edges,
        policy=TraversalPolicy(default_depth=1, max_depth=2),
    )
    assert [node["section_id"] for node in results] == ["B", "C"]
    assert results[-1]["traversal_depth"] == 2
