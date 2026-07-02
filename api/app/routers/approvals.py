from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from psycopg.types.json import Jsonb

from api.app.db import get_connection


router = APIRouter(prefix="/approvals", tags=["approvals"])


class ApprovePayload(BaseModel):
    attestation: str = Field(min_length=10)


class RejectPayload(BaseModel):
    reason: str = Field(min_length=10)


class DeferPayload(BaseModel):
    note: str = Field(min_length=5)


@router.get("")
def list_approvals(status: str = "pending") -> list[dict[str, Any]]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM approval_cards WHERE status = %s ORDER BY created_at, id",
            (status,),
        ).fetchall()


@router.get("/{card_id}")
def get_approval(card_id: int) -> dict[str, Any]:
    card = _get_card(card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Approval card not found")
    return card


@router.post("/{card_id}/approve")
def approve(card_id: int, payload: ApprovePayload) -> dict[str, Any]:
    with get_connection() as conn:
        card = _get_card_for_update(conn, card_id)
        _ensure_pending(card)
        receipt_id = conn.execute(
            """
            INSERT INTO receipts (subject_table, subject_id, action, payload)
            VALUES ('approval_cards', %s, 'approve', %s)
            RETURNING id
            """,
            (card_id, Jsonb({"attestation": payload.attestation})),
        ).fetchone()["id"]
        conn.execute(
            """
            INSERT INTO decisions_audit (subject_table, subject_id, decision, actor, reason, write_path)
            VALUES ('approval_cards', %s, 'approved', 'human', %s, 'manual')
            """,
            (card_id, payload.attestation),
        )
        updated = conn.execute(
            "UPDATE approval_cards SET status = 'approved', updated_at = now() WHERE id = %s RETURNING *",
            (card_id,),
        ).fetchone()
    return {"status": updated["status"], "card": updated, "receipt_id": receipt_id}


@router.post("/{card_id}/reject")
def reject(card_id: int, payload: RejectPayload) -> dict[str, Any]:
    with get_connection() as conn:
        card = _get_card_for_update(conn, card_id)
        _ensure_pending(card)
        conn.execute(
            """
            INSERT INTO decisions_audit (subject_table, subject_id, decision, actor, reason, write_path)
            VALUES ('approval_cards', %s, 'rejected', 'human', %s, 'manual')
            """,
            (card_id, payload.reason),
        )
        updated = conn.execute(
            "UPDATE approval_cards SET status = 'rejected', updated_at = now() WHERE id = %s RETURNING *",
            (card_id,),
        ).fetchone()
    return {"status": updated["status"], "card": updated}


@router.post("/{card_id}/defer")
def defer(card_id: int, payload: DeferPayload) -> dict[str, Any]:
    with get_connection() as conn:
        card = _get_card_for_update(conn, card_id)
        _ensure_pending(card)
        conn.execute(
            """
            INSERT INTO decisions_audit (subject_table, subject_id, decision, actor, reason, write_path)
            VALUES ('approval_cards', %s, 'deferred', 'human', %s, 'manual')
            """,
            (card_id, payload.note),
        )
        updated = conn.execute(
            "UPDATE approval_cards SET status = 'deferred', updated_at = now() WHERE id = %s RETURNING *",
            (card_id,),
        ).fetchone()
    return {"status": updated["status"], "card": updated}


def _get_card(card_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM approval_cards WHERE id = %s", (card_id,)).fetchone()


def _get_card_for_update(conn, card_id: int) -> dict[str, Any]:
    card = conn.execute("SELECT * FROM approval_cards WHERE id = %s FOR UPDATE", (card_id,)).fetchone()
    if card is None:
        raise HTTPException(status_code=404, detail="Approval card not found")
    return card


def _ensure_pending(card: dict[str, Any]) -> None:
    if card["status"] != "pending":
        raise HTTPException(status_code=409, detail="Approval card is not pending")
