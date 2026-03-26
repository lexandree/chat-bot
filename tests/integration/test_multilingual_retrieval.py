from bot.handlers.chat import handle_chat_message
from bot.main import build_application


def test_cross_language_and_noisy_input_are_accepted():
    app = build_application()
    response = handle_chat_message({"text": "Jobcenter dokum3nty???", "language_tags": ["de", "ru"]}, app)
    assert response["kind"] in {"answer", "clarification"}

