from bot.main import build_application
from evaluation.load_cases import load_evaluation_cases
from evaluation.run_benchmark import run_benchmark


def test_benchmark_runner_produces_results_for_each_case():
    app = build_application()
    cases = load_evaluation_cases("tests/fixtures/evaluation_cases.json")
    results = run_benchmark(cases, app)
    assert len(results) == len(cases)
    assert all(result["kind"] == "answer" for result in results)
    assert all(result["citations"] >= 1 for result in results)
