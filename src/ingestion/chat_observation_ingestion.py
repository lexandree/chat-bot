"""Import reviewable claims from community conversations."""

from __future__ import annotations

from uuid import uuid4


def ingest_observation(text: str, source_reference: str) -> dict[str, object]:
    return {
        "claim_id": str(uuid4()),
        "claim_text": text,
        "claim_type": "community_observation",
        "confidence": 0.5,
        "trust_state": "draft",
        "source_reference": source_reference,
    }

