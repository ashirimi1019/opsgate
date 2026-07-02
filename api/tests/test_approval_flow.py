from __future__ import annotations

import os

from fastapi.testclient import TestClient

from api.app.main import create_app
from api.tests.conftest import database_test_dsn


def test_approve_card_requires_attestation_and_writes_receipt(migrated_conn):
    os.environ["DATABASE_URL"] = database_test_dsn()
    card_id = _insert_card(migrated_conn)
    client = TestClient(create_app())

    missing = client.post(f"/approvals/{card_id}/approve", json={})
    assert missing.status_code == 422

    response = client.post(
        f"/approvals/{card_id}/approve",
        json={"attestation": "I reviewed the evidence and approve this action."},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "approved"
    assert isinstance(payload["receipt_id"], int)

    receipt = migrated_conn.execute(
        "SELECT subject_table, subject_id, action FROM receipts WHERE id = %s",
        (payload["receipt_id"],),
    ).fetchone()
    assert receipt == ("approval_cards", card_id, "approve")


def test_reject_requires_reason_and_does_not_write_receipt(migrated_conn):
    os.environ["DATABASE_URL"] = database_test_dsn()
    card_id = _insert_card(migrated_conn)
    client = TestClient(create_app())

    missing = client.post(f"/approvals/{card_id}/reject", json={})
    assert missing.status_code == 422

    response = client.post(
        f"/approvals/{card_id}/reject",
        json={"reason": "Evidence does not support the proposed action."},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    receipt_count = migrated_conn.execute("SELECT count(*) FROM receipts").fetchone()[0]
    assert receipt_count == 0


def test_defer_requires_note_and_records_deferred_status(migrated_conn):
    os.environ["DATABASE_URL"] = database_test_dsn()
    card_id = _insert_card(migrated_conn)
    client = TestClient(create_app())

    missing = client.post(f"/approvals/{card_id}/defer", json={})
    assert missing.status_code == 422

    response = client.post(
        f"/approvals/{card_id}/defer",
        json={"note": "Waiting for a second source."},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "deferred"


def _insert_card(conn) -> int:
    company_id = conn.execute(
        "INSERT INTO companies (name) VALUES ('Acme') RETURNING id",
    ).fetchone()[0]
    return conn.execute(
        """
        INSERT INTO approval_cards (subject_table, subject_id, title, body, write_path)
        VALUES ('companies', %s, 'Review Acme', 'Approve a seeded task', 'assistant')
        RETURNING id
        """,
        (company_id,),
    ).fetchone()[0]
