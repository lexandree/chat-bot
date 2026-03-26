"""Minimal benchmark runner for the MVP."""

from __future__ import annotations

from bot.handlers.chat import handle_chat_message


def run_benchmark(cases: list[dict[str, object]], services: dict[str, object]) -> list[dict[str, object]]:
    results = []
    for case in cases:
        response = handle_chat_message({"text": case["prompt_text"], "language_tags": [case["language"]]}, services)
        results.append({"case_id": case["case_id"], "kind": response["kind"], "citations": len(response["citations"])})
    return results
