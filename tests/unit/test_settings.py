import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import app.settings as settings_module
from app.settings import _load_dotenv_values, load_settings


@contextmanager
def _patched_env(**overrides: str | None):
    previous = {key: os.environ.get(key) for key in overrides}
    try:
        for key, value in overrides.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

@contextmanager
def _patched_dotenv(content: str | None):
    with TemporaryDirectory() as tmp_dir:
        env_path = Path(tmp_dir) / ".env"
        original = settings_module._dotenv_path
        try:
            if content is not None:
                env_path.write_text(content, encoding="utf-8")
            settings_module._dotenv_path = lambda: env_path
            yield
        finally:
            settings_module._dotenv_path = original


def test_load_settings_defaults():
    with _patched_dotenv(None):
        with _patched_env(
            NEO4J_URI=None,
            EMBEDDING_VECTOR_DIMENSIONS=None,
            EMBEDDING_NORMALIZED=None,
            ENABLE_EMBEDDING_ROUTER=None,
            INTERACTIVE_EMBEDDING_ROUTING_MODE=None,
            GRAPH_WRITE_EMBEDDING_ROUTING_MODE=None,
            BULK_RUNTIME_CONTOUR=None,
            BULK_ALLOWED_SOURCE_TYPES=None,
            BULK_CANDIDATE_REVIEW_STATE=None,
            MEMORY_RETENTION_DAYS=None,
        ):
            settings = load_settings()
            assert settings.neo4j_uri.startswith("bolt://")
            assert settings.embedding_vector_dimensions == 1024
            assert settings.embedding_normalized is True
            assert settings.enable_embedding_router is False
            assert settings.interactive_routing_mode == "prefer_local_with_api_failover"
            assert settings.graph_write_routing_mode == "local_only"
            assert settings.bulk_runtime_contour == "operator_managed"
            assert settings.legal_runtime_contour == "operator_managed"
            assert settings.bulk_allowed_source_types == ("law", "official_guidance")
            assert settings.bulk_candidate_review_state == "pending"
            assert settings.legal_managed_smoke_limit == 5
            assert settings.memory_retention_days == 30


def test_load_settings_rejects_xxs_variant():
    previous = os.environ.get("EMBEDDING_VARIANT")
    os.environ["EMBEDDING_VARIANT"] = "XXS"
    try:
        try:
            load_settings()
        except ValueError as exc:
            assert "XXS" in str(exc)
        else:  # pragma: no cover - defensive
            raise AssertionError("Expected invalid XXS variant to raise")
    finally:
        if previous is None:
            os.environ.pop("EMBEDDING_VARIANT", None)
        else:
            os.environ["EMBEDDING_VARIANT"] = previous


def test_load_settings_rejects_invalid_bulk_runtime_contour():
    previous = os.environ.get("BULK_RUNTIME_CONTOUR")
    os.environ["BULK_RUNTIME_CONTOUR"] = "unknown"
    try:
        try:
            load_settings()
        except ValueError as exc:
            assert "bulk runtime contour" in str(exc)
        else:  # pragma: no cover - defensive
            raise AssertionError("Expected invalid bulk runtime contour to raise")
    finally:
        if previous is None:
            os.environ.pop("BULK_RUNTIME_CONTOUR", None)
        else:
            os.environ["BULK_RUNTIME_CONTOUR"] = previous


def test_load_settings_rejects_invalid_legal_runtime_contour():
    previous = os.environ.get("LEGAL_RUNTIME_CONTOUR")
    os.environ["LEGAL_RUNTIME_CONTOUR"] = "unknown"
    try:
        try:
            load_settings()
        except ValueError as exc:
            assert "legal runtime contour" in str(exc)
        else:  # pragma: no cover - defensive
            raise AssertionError("Expected invalid legal runtime contour to raise")
    finally:
        if previous is None:
            os.environ.pop("LEGAL_RUNTIME_CONTOUR", None)
        else:
            os.environ["LEGAL_RUNTIME_CONTOUR"] = previous


def test_load_dotenv_values_reads_repo_env_file():
    with _patched_dotenv("NEO4J_URI=neo4j+s://example.databases.neo4j.io\n"):
        values = _load_dotenv_values()
    assert values["NEO4J_URI"] == "neo4j+s://example.databases.neo4j.io"
