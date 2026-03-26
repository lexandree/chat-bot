from bot.handlers.chat import handle_chat_message
from bot.main import build_application


def test_end_to_end_answer_flow_returns_grounded_answer():
    app = build_application()
    response = handle_chat_message({"text": "Какие документы нужны для пособия?", "language_tags": ["ru"]}, app)
    assert response["kind"] == "answer"
    assert len(response["citations"]) >= 1
    assert "Retrieval mode:" in response["answer"]
