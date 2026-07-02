from __future__ import annotations

import os
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
MIGRATIONS = ROOT / "api" / "migrations"


def _dsn() -> str:
    return os.environ.get(
        "OPSGATE_TEST_DSN",
        "postgresql://opsgate:opsgate@localhost:55432/opsgate",
    )


@pytest.fixture()
def pg():
    try:
        import psycopg
    except ImportError as exc:
        pytest.skip(f"psycopg unavailable for guardrail tests: {exc}")
    return psycopg


@pytest.fixture()
def conn(pg):
    try:
        connection = pg.connect(_dsn(), autocommit=True)
    except pg.OperationalError as exc:
        pytest.skip(f"Postgres unavailable for guardrail tests: {exc}")

    with connection:
        with connection.cursor() as cur:
            cur.execute("DROP SCHEMA IF EXISTS public CASCADE")
            cur.execute("CREATE SCHEMA public")
            cur.execute("GRANT ALL ON SCHEMA public TO PUBLIC")
            for migration in sorted(MIGRATIONS.glob("*.sql")):
                cur.execute(migration.read_text(encoding="utf-8"))
        yield connection


def test_update_receipts_raises(conn, pg):
    receipt_id = _insert_receipt(conn)

    with pytest.raises(pg.errors.RaiseException, match="receipts are immutable"):
        conn.execute(
            "UPDATE receipts SET payload = jsonb_set(payload, '{changed}', 'true') WHERE id = %s",
            (receipt_id,),
        )


def test_delete_receipts_raises(conn, pg):
    receipt_id = _insert_receipt(conn)

    with pytest.raises(pg.errors.RaiseException, match="receipts are immutable"):
        conn.execute("DELETE FROM receipts WHERE id = %s", (receipt_id,))


def test_transaction_status_update_without_fresh_evidence_raises(conn, pg):
    transaction_id = _insert_transaction(conn)

    with pytest.raises(pg.errors.RaiseException, match="fresh decision evidence"):
        conn.execute(
            "UPDATE transactions SET status = 'approved' WHERE id = %s",
            (transaction_id,),
        )


def test_transaction_status_update_with_fresh_evidence_passes(conn):
    transaction_id = _insert_transaction(conn)
    conn.execute(
        """
        INSERT INTO decision_evidence (subject_table, subject_id, source, summary)
        VALUES ('transactions', %s, 'test', 'fresh status evidence')
        """,
        (transaction_id,),
    )

    conn.execute(
        "UPDATE transactions SET status = 'approved' WHERE id = %s",
        (transaction_id,),
    )

    status = conn.execute(
        "SELECT status FROM transactions WHERE id = %s",
        (transaction_id,),
    ).fetchone()[0]
    assert status == "approved"


def _insert_company(conn) -> int:
    return conn.execute(
        "INSERT INTO companies (name) VALUES ('Acme') RETURNING id",
    ).fetchone()[0]


def _insert_transaction(conn) -> int:
    company_id = _insert_company(conn)
    return conn.execute(
        """
        INSERT INTO transactions (company_id, reference, amount_cents, currency, status, write_path)
        VALUES (%s, 'INV-1001', 120000, 'USD', 'draft', 'manual')
        RETURNING id
        """,
        (company_id,),
    ).fetchone()[0]


def _insert_receipt(conn) -> int:
    return conn.execute(
        """
        INSERT INTO receipts (subject_table, subject_id, action, payload)
        VALUES ('transactions', 1, 'created', '{"reference": "INV-1001"}')
        RETURNING id
        """,
    ).fetchone()[0]
