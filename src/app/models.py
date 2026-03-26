"""Application-side transactional models and domain records."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class UserAccount:
    user_id: str
    telegram_id: int
    display_name: str
    language_preference: str = "ru"
    created_at: datetime | None = None
    last_seen_at: datetime | None = None


@dataclass(slots=True)
class GroupMembership:
    membership_id: str
    user_id: str
    group_id: int
    membership_state: str
    observed_at: datetime | None = None


@dataclass(slots=True)
class ConversationMemory:
    memory_id: str
    user_id: str
    memory_scope: str
    memory_text: str
    compression_state: str = "active"
    created_at: datetime | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None


@dataclass(slots=True)
class ReviewTask:
    review_task_id: str
    claim_id: str
    assigned_reviewer: str
    status: str
    decision: str | None = None
    decision_note: str | None = None
    created_at: datetime | None = None
    resolved_at: datetime | None = None


@dataclass(slots=True)
class EvaluationCase:
    case_id: str
    prompt_text: str
    expected_topic: str
    expected_constraints: list[str]
    success_outcome: str
    language: str
    created_at: datetime | None = None

