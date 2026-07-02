from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import psycopg
from psycopg.rows import dict_row


ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS_DIR = ROOT / "api" / "migrations"
DEFAULT_DATABASE_URL = "postgresql://opsgate:opsgate@localhost:55432/opsgate"


def database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    with psycopg.connect(database_url(), row_factory=dict_row) as conn:
        yield conn


def run_migrations() -> None:
    with psycopg.connect(database_url(), autocommit=True) as conn:
        with conn.cursor() as cur:
            for migration in sorted(MIGRATIONS_DIR.glob("*.sql")):
                cur.execute(migration.read_text(encoding="utf-8"))


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "migrate":
        run_migrations()
        print("Migrations applied.")
        return 0

    print("Usage: python -m api.app.db migrate", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
