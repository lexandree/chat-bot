"""Seed evaluation-case loading from JSON fixtures."""

from __future__ import annotations

import json
from pathlib import Path


def load_evaluation_cases(path: str) -> list[dict[str, object]]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)

