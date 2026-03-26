"""Shared test fixtures used across the codebase."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def load_fixture(name: str):
    fixture_path = ROOT / "tests" / "fixtures" / name
    with fixture_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


class BaseTestCase(unittest.TestCase):
    """Shared base class for unittest-driven tests."""

