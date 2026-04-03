from bot.main import build_application
from evaluation.load_cases import load_evaluation_cases, load_validation_question_set
from evaluation.run_benchmark import compare_validation_modes, run_benchmark


def test_benchmark_runner_produces_results_for_each_case():
    app = build_application()
    cases = load_evaluation_cases("tests/fixtures/evaluation_cases.json")
    results = run_benchmark(cases, app)
    assert len(results) == len(cases)
    assert all(result["kind"] == "answer" for result in results)
    assert all(result["citations"] >= 1 for result in results)


def test_validation_benchmark_records_results_for_each_question():
    app = build_application()
    question_set = load_validation_question_set("tests/fixtures/legal_enrichment_validation_cases.json")
    result = compare_validation_modes(question_set, app)
    assert result["baseline"]["result_count"] == len(question_set["questions"])
    assert result["enriched"]["result_count"] == len(question_set["questions"])
    assert result["go_no_go"] in {"go", "no-go"}
