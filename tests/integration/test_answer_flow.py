from bot.handlers.chat import handle_chat_message
from bot.main import build_application, run_validation_cycle
from orchestration.answer_service import synthesize_answer


def test_end_to_end_answer_flow_returns_grounded_answer():
    app = build_application()
    response = handle_chat_message({"text": "Какие документы нужны для пособия?", "language_tags": ["ru"]}, app)
    assert response["kind"] == "answer"
    assert len(response["citations"]) >= 1
    assert "Retrieval mode:" in response["answer"]


def test_answer_flow_counts_only_approved_003_candidates_as_trusted():
    response = synthesize_answer(
        {
            "query": {"normalized_text": "docs"},
            "citations": [{"citation_id": "C1"}],
            "claims": [
                {"candidate_claim_id": "c1", "review_state": "pending"},
                {"candidate_claim_id": "c2", "review_state": "approved"},
            ],
        }
    )
    assert response["trusted_claim_count"] == 1


def test_validation_question_set_loading_is_available_through_application_cycle():
    app = build_application()
    result = run_validation_cycle(app, "tests/fixtures/legal_enrichment_validation_cases.json")
    assert result["question_set_id"] == "legal-enrichment-set-v1"
