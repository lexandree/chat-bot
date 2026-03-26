"""User-query normalization and intent hints."""

from __future__ import annotations

import re
from uuid import uuid4


def normalize_query(text: str) -> str:
    lowered = text.lower().strip()
    collapsed = re.sub(r"\s+", " ", lowered)
    return collapsed


def build_user_query_record(raw_text: str, language_tags: list[str] | None = None) -> dict[str, object]:
    return {
        "query_id": str(uuid4()),
        "raw_text": raw_text,
        "normalized_text": normalize_query(raw_text),
        "language_tags": language_tags or [],
        "source_channel": "telegram",
    }

