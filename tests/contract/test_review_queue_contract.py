from bot.handlers.review_commands import create_candidate_review_command, handle_review_command


def test_review_contract_uses_only_supported_decisions():
    claim = {"claim_id": "c1", "trust_state": "draft"}
    response = handle_review_command(claim, "approve")
    assert response["trust_state"] == "verified"


def test_candidate_review_contract_uses_review_state_transitions():
    claim = {"candidate_claim_id": "cc1", "review_state": "pending"}
    response = handle_review_command(claim, "approve")
    assert response["review_state"] == "approved"


def test_candidate_review_task_contains_run_and_assignment():
    task = create_candidate_review_command(
        {"candidate_claim_id": "cc1", "run_id": "run-1", "review_state": "pending"},
        assigned_reviewer="mod-1",
    )
    assert task["candidate_claim_id"] == "cc1"
    assert task["assigned_reviewer"] == "mod-1"
