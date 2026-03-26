"""Small fallback runner for environments without pytest."""

from __future__ import annotations

import importlib
import inspect
import pkgutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def iter_test_modules():
    for package_name in ("tests.unit", "tests.integration", "tests.contract"):
        package = importlib.import_module(package_name)
        for module_info in pkgutil.iter_modules(package.__path__, package_name + "."):
            yield importlib.import_module(module_info.name)


def main() -> int:
    failures = []
    executed = 0
    for module in iter_test_modules():
        for name, obj in inspect.getmembers(module):
            if name.startswith("test_") and callable(obj):
                executed += 1
                try:
                    obj()
                except Exception as exc:  # pragma: no cover - CLI helper
                    failures.append(f"{module.__name__}.{name}: {exc}")
    print(f"Executed {executed} tests")
    if failures:
        print("Failures:")
        for failure in failures:
            print(f" - {failure}")
        return 1
    print("All tests passed")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI helper
    raise SystemExit(main())

