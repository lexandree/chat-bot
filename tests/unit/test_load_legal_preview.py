from ingestion.load_legal_preview import (
    _document_embedding_text,
    _fragment_payload,
    _law_progress_summary,
    _preview_section_ranges,
    _progress_line,
    select_documents,
)


def test_select_documents_filters_by_law_code():
    payload = {
        "imported_sources": [
            {"law_code": "AufenthG", "documents": [{"source_id": "AufenthG:§ 1"}]},
            {"law_code": "AsylG", "documents": [{"source_id": "AsylG:§ 1"}]},
        ]
    }
    selected = select_documents(payload, {"AsylG"})
    assert selected == [{"source_id": "AsylG:§ 1"}]


def test_fragment_payload_uses_section_ref_for_bounds():
    payload = _fragment_payload(
        {
            "source_id": "AufenthG:§ 4",
            "section_ref": "§ 4",
            "language": "de",
            "body_text": "Ausländer bedürfen eines Aufenthaltstitels.",
        }
    )
    assert payload["fragment_id"] == "AufenthG:§ 4:fragment:1"
    assert payload["start_ref"] == "§ 4"
    assert payload["text"]


def test_law_progress_summary_groups_documents_by_law():
    summary = _law_progress_summary(
        [
            {"law_code": "AsylG", "source_id": "AsylG:§ 2"},
            {"law_code": "AufenthG", "source_id": "AufenthG:§ 10"},
            {"law_code": "AsylG", "source_id": "AsylG:§ 1"},
        ]
    )
    assert summary == [
        {
            "law_code": "AsylG",
            "source_document_count": 2,
            "first_source_id": "AsylG:§ 1",
            "last_source_id": "AsylG:§ 2",
        },
        {
            "law_code": "AufenthG",
            "source_document_count": 1,
            "first_source_id": "AufenthG:§ 10",
            "last_source_id": "AufenthG:§ 10",
        },
    ]


def test_progress_line_formats_bar_and_percentage():
    line = _progress_line(12, 24, width=12)
    assert line == "[######------] 12/24  50.0%"


def test_document_embedding_text_includes_law_section_title_and_body():
    text = _document_embedding_text(
        {
            "law_code": "AufenthG",
            "section_ref": "§ 4",
            "title": "Erfordernis eines Aufenthaltstitels",
            "body_text": "Ausländer bedürfen eines Aufenthaltstitels.",
        }
    )
    assert "AufenthG" in text
    assert "§ 4" in text
    assert "Aufenthaltstitels" in text
    assert "Ausländer bedürfen" in text


def test_preview_section_ranges_preserve_preview_order_per_law():
    ranges = _preview_section_ranges(
        [
            {"law_code": "AufenthG", "section_ref": "§ 1", "source_id": "AufenthG:§ 1"},
            {"law_code": "AsylG", "section_ref": "§ 1", "source_id": "AsylG:§ 1"},
            {"law_code": "AufenthG", "section_ref": "§ 107", "source_id": "AufenthG:§ 107"},
            {"law_code": "AsylG", "section_ref": "§ 89", "source_id": "AsylG:§ 89"},
        ]
    )
    assert ranges == {
        "AufenthG": {
            "first_section_ref": "§ 1",
            "last_section_ref": "§ 107",
            "first_source_id": "AufenthG:§ 1",
            "last_source_id": "AufenthG:§ 107",
        },
        "AsylG": {
            "first_section_ref": "§ 1",
            "last_section_ref": "§ 89",
            "first_source_id": "AsylG:§ 1",
            "last_source_id": "AsylG:§ 89",
        },
    }
