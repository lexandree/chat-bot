from retrieval.trust_filter import filter_trusted_claims


def test_unverified_claims_are_excluded_from_trusted_answers():
    claims = [
        {"claim_id": "a", "trust_state": "draft"},
        {"claim_id": "b", "trust_state": "verified"},
    ]
    assert filter_trusted_claims(claims) == [{"claim_id": "b", "trust_state": "verified"}]

