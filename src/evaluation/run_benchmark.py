"""Minimal benchmark runner for the MVP."""

from __future__ import annotations

from bot.handlers.chat import handle_chat_message


def run_benchmark(cases: list[dict[str, object]], services: dict[str, object]) -> list[dict[str, object]]:
    results = []
    for case in cases:
        response = handle_chat_message({"text": case["prompt_text"], "language_tags": [case["language"]]}, services)
        results.append({"case_id": case["case_id"], "kind": response["kind"], "citations": len(response["citations"])})
    return results


def run_validation_benchmark(
    question_set: dict[str, object],
    services: dict[str, object],
    *,
    mode: str,
) -> dict[str, object]:
    questions = list(question_set.get("questions", []))
    results = []
    for question in questions:
        response = handle_chat_message(
            {"text": question["prompt_text"], "language_tags": [question["language"]]},
            services,
        )
        results.append(
            {
                "question_id": question["question_id"],
                "mode": mode,
                "outcome_label": "grounded" if response["citations"] else "ungrounded",
                "observed_support_refs": [citation["citation_id"] for citation in response["citations"]],
                "review_notes": f"{mode} mode citations={len(response['citations'])}",
            }
        )
    return {
        "question_set_id": question_set["question_set_id"],
        "mode": mode,
        "result_count": len(results),
        "results": results,
    }


def compare_validation_modes(
    question_set: dict[str, object],
    services: dict[str, object],
) -> dict[str, object]:
    baseline = run_validation_benchmark(question_set, services, mode="baseline")
    enriched = run_validation_benchmark(question_set, services, mode="enriched")
    return {
        "question_set_id": question_set["question_set_id"],
        "baseline_run_ref": "baseline",
        "enriched_run_ref": "enriched",
        "baseline": baseline,
        "enriched": enriched,
        "go_no_go": "go" if enriched["result_count"] >= baseline["result_count"] else "no-go",
    }
