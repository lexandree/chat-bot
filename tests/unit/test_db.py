from app.db import build_database_runtime


def test_build_database_runtime_without_sqlalchemy_dependency():
    runtime = build_database_runtime("sqlite:///memory")
    assert runtime.dsn == "sqlite:///memory"
    assert runtime.sqlalchemy_available in {True, False}

