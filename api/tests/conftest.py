from __future__ import annotations

import os
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "api" / "migrations"
TEST_DSN = "postgresql://opsgate:opsgate@localhost:55432/opsgate"


def database_test_dsn() -> str:
    return os.environ.get("OPSGATE_TEST_DSN", TEST_DSN)


@pytest.fixture()
def pg():
    try:
        import psycopg
    except ImportError as exc:
        pytest.skip(f"psycopg unavailable for database tests: {exc}")
    return psycopg


@pytest.fixture()
def migrated_conn(pg):
    try:
        connection = pg.connect(database_test_dsn(), autocommit=True)
    except pg.OperationalError as exc:
        pytest.skip(f"Postgres unavailable for database tests: {exc}")

    with connection:
        reset_schema(connection)
        yield connection


def reset_schema(connection) -> None:
    with connection.cursor() as cur:
        cur.execute("DROP SCHEMA IF EXISTS public CASCADE")
        cur.execute("CREATE SCHEMA public")
        cur.execute("GRANT ALL ON SCHEMA public TO PUBLIC")
        for migration in sorted(MIGRATIONS.glob("*.sql")):
            cur.execute(migration.read_text(encoding="utf-8"))
