from evaluation.load_cases import load_legal_validation_set
from evaluation.run_benchmark import run_structural_legal_validation
from ingestion.legal_structure_builder import build_structural_legal_graph
from retrieval.legal_reference_resolver import resolve_exact_reference
from retrieval.legal_traversal import traverse_structural_context


def test_structural_validation_cycle_runs_against_fixed_fixture():
    graph = build_structural_legal_graph(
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
        ]
    )
    sections = graph["legal_sections"]
    sections_by_id = {section["section_id"]: section for section in sections}
    validation_set = load_legal_validation_set("tests/fixtures/legal_extraction_validation_cases.json")
    result = run_structural_legal_validation(
        validation_set,
        resolver=lambda text, as_of=None: resolve_exact_reference(sections, text, as_of=as_of),
        traversal=lambda section_id: traverse_structural_context(
            section_id,
            sections_by_id=sections_by_id,
            edges=graph["typed_edges"],
        ),
    )
    assert result["mode"] == "structural_baseline"
    assert result["result_count"] == len(validation_set["cases"])
    assert any(item["observed_support_refs"] for item in result["results"])
