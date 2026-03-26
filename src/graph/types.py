"""Shared graph-side types for provenance and trust state."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


TRUST_STATES = {"draft", "verified", "rejected", "deprecated"}


@dataclass(slots=True)
class ProvenanceRecord:
    source_id: str
    source_type: str
    source_ref: str
    imported_at: datetime = field(default_factory=datetime.utcnow)
    extractor_version: str = "manual-v1"
    freshness_status: str = "current"


@dataclass(slots=True)
class TrustState:
    state: str = "draft"

    def __post_init__(self) -> None:
        if self.state not in TRUST_STATES:
            raise ValueError(f"Unsupported trust state: {self.state}")

