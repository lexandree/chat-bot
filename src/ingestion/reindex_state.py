"""Operational state models for resumable reindex jobs."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ReindexJob:
    job_id: str
    target_profile_id: str
    backend_name: str
    status: str = "planned"
    processed_count: int = 0
    updated_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    resume_cursor: int = 0


@dataclass(slots=True)
class ReindexItemState:
    entity_id: str
    state: str = "pending"
    last_error: str = ""


@dataclass(slots=True)
class ReindexExecutionState:
    job: ReindexJob
    items: list[ReindexItemState] = field(default_factory=list)
