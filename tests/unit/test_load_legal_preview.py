from ingestion.load_legal_preview import (
    _context_exceeded_details,
    _chunked,
    _document_embedding_text,
    _document_embedding_header,
    _format_eta,
    _format_rate,
    _fragment_payload,
    _is_context_exceeded_error,
    _law_progress_summary,
    _preview_section_ranges,
    _progress_line,
    _render_status_line,
    _split_body_text_for_context,
    _text_length_stats,
    _weighted_average_embeddings,
    select_documents,
)
from retrieval.llama_server_client import LlamaServerHTTPError


def test_select_documents_filters_by_law_code():
    payload = {
        "imported_sources": [
            {"law_code": "AufenthG", "documents": [{"source_id": "AufenthG:§ 1"}]},
            {"law_code": "AsylG", "documents": [{"source_id": "AsylG:§ 1"}]},
        ]
    }
    selected = select_documents(payload, {"AsylG"})
    assert selected == [{"source_id": "AsylG:§ 1"}]


def test_chunked_splits_items_by_batch_size():
    chunks = _chunked([{"n": 1}, {"n": 2}, {"n": 3}], 2)
    assert chunks == [[{"n": 1}, {"n": 2}], [{"n": 3}]]


def test_text_length_stats_reports_median_and_max():
    stats = _text_length_stats(["a bb", "aaaa", "one two three"])
    assert stats["count"] == 3
    assert stats["median_chars"] == 4
    assert stats["max_chars"] == 13
    assert stats["median_words"] == 2
    assert stats["max_words"] == 3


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


def test_format_rate_handles_missing_and_numeric_values():
    assert _format_rate(None, "tok") == "tok=n/a"
    assert _format_rate(12.345, "docs") == "docs=12.3/s"


def test_format_eta_handles_missing_and_short_durations():
    assert _format_eta(None) == "eta=n/a"
    assert _format_eta(75) == "eta=01:15"


def test_render_status_line_includes_elapsed_docs_and_tokens():
    line = _render_status_line(6, 12, started_at=0.0, prompt_tokens=120)
    assert "6/12" in line
    assert "elapsed=" in line
    assert "eta=" in line
    assert "docs=" in line
    assert "embed=" in line
    assert "tok=" in line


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


def test_document_embedding_header_excludes_body_text():
    header = _document_embedding_header(
        {
            "law_code": "AufenthG",
            "section_ref": "§ 4",
            "title": "Erfordernis eines Aufenthaltstitels",
            "body_text": "Ausländer bedürfen eines Aufenthaltstitels.",
        }
    )
    assert "AufenthG" in header
    assert "§ 4" in header
    assert "Aufenthaltstitels" in header
    assert "Ausländer bedürfen" not in header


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


def test_context_exceeded_detection_extracts_request_and_context_tokens():
    exc = RuntimeError(
        "Local backend unavailable for local_only: HTTP 400: Bad Request | "
        "request (4119 tokens) exceeds the available context size (4096 tokens), try increasing it"
    )
    assert _is_context_exceeded_error(
        RuntimeError("outer", exc)
    ) is False
    wrapped = RuntimeError("outer")
    wrapped.__cause__ = LlamaServerHTTPError(
        400,
        "Bad Request",
        "request (4119 tokens) exceeds the available context size (4096 tokens), try increasing it",
    )
    assert _is_context_exceeded_error(wrapped) is True
    assert _context_exceeded_details(wrapped) == (4119, 4096)


def test_split_body_text_for_context_creates_multiple_chunks_when_needed():
    body = " ".join(f"word{i}" for i in range(1000))
    chunks = _split_body_text_for_context(
        body,
        requested_tokens=5000,
        context_tokens=4096,
    )
    assert len(chunks) >= 2
    assert "word0" in chunks[0]


def test_weighted_average_embeddings_respects_weights():
    vector = _weighted_average_embeddings([[1.0, 0.0], [0.0, 1.0]], [3, 1])
    assert vector == [0.75, 0.25]
