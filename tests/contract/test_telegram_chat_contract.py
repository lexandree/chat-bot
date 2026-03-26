from bot.handlers.chat import handle_chat_message
from bot.main import build_application


def test_answer_response_contains_citations_and_next_step():
    app = build_application()
    response = handle_chat_message({"text": "Need help with benefit documents", "language_tags": ["en"]}, app)
    assert response["kind"] == "answer"
    assert response["citations"]
    assert response["next_step"]

