from bot.handlers.chat import handle_chat_message
from bot.main import build_application, run_validation_cycle


def test_answer_response_contains_citations_and_next_step():
    app = build_application()
    response = handle_chat_message({"text": "Need help with benefit documents", "language_tags": ["en"]}, app)
    assert response["kind"] == "answer"
    assert response["citations"]
    assert response["next_step"]


def test_validation_cycle_returns_baseline_and_enriched_sections():
    app = build_application()
    result = run_validation_cycle(app, "tests/fixtures/legal_enrichment_validation_cases.json")
    assert result["baseline"]["mode"] == "baseline"
    assert result["enriched"]["mode"] == "enriched"
