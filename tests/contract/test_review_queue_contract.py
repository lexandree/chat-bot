from bot.handlers.review_commands import handle_review_command


def test_review_contract_uses_only_supported_decisions():
    claim = {"claim_id": "c1", "trust_state": "draft"}
    response = handle_review_command(claim, "approve")
    assert response["trust_state"] == "verified"

