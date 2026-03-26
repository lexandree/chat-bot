"""Optional SQLAlchemy integration with safe fallbacks for local tests."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import DeclarativeBase, sessionmaker
except ImportError:  # pragma: no cover - dependency may be absent in the sandbox
    create_engine = None
    sessionmaker = None

    class DeclarativeBase:  # type: ignore[override]
        """Fallback base type when SQLAlchemy is not installed."""

        metadata: dict[str, Any] = {}


class Base(DeclarativeBase):
    """Shared declarative base for SQL-backed models."""


@dataclass(slots=True)
class DatabaseRuntime:
    dsn: str
    engine: Any
    session_factory: Any
    sqlalchemy_available: bool


def build_database_runtime(dsn: str) -> DatabaseRuntime:
    """Create engine and session factory when SQLAlchemy is available."""

    if create_engine is None or sessionmaker is None:
        return DatabaseRuntime(
            dsn=dsn,
            engine=None,
            session_factory=None,
            sqlalchemy_available=False,
        )

    engine = create_engine(dsn, future=True)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return DatabaseRuntime(dsn=dsn, engine=engine, session_factory=factory, sqlalchemy_available=True)

