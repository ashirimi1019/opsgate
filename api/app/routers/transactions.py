from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from psycopg import sql
from psycopg.types.json import Jsonb

from api.app.db import get_connection


router = APIRouter(prefix="/transactions", tags=["transactions"])


class TransactionCreate(BaseModel):
    company_id: int
    contact_id: int | None = None
    reference: str
    amount_cents: int
    currency: str = "USD"
    status: str = "draft"
    write_path: str = "manual"
    metadata: dict[str, Any] | None = None


class TransactionUpdate(BaseModel):
    company_id: int | None = None
    contact_id: int | None = None
    reference: str | None = None
    amount_cents: int | None = None
    currency: str | None = None
    status: str | None = None
    write_path: str | None = None
    metadata: dict[str, Any] | None = None


@router.get("")
def list_transactions(company_id: int | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM transactions"
    params: tuple[Any, ...] = ()
    if company_id is not None:
        query += " WHERE company_id = %s"
        params = (company_id,)
    query += " ORDER BY created_at DESC, id DESC"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


@router.post("", status_code=201)
def create_transaction(payload: TransactionCreate) -> dict[str, Any]:
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO transactions
                (company_id, contact_id, reference, amount_cents, currency, status, write_path, metadata)
            VALUES (%s, %s, %s, %s, %s, %s, %s, COALESCE(%s, '{}'::jsonb))
            RETURNING *
            """,
            (
                payload.company_id,
                payload.contact_id,
                payload.reference,
                payload.amount_cents,
                payload.currency,
                payload.status,
                payload.write_path,
                Jsonb(payload.metadata or {}),
            ),
        ).fetchone()


@router.get("/{transaction_id}")
def get_transaction(transaction_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM transactions WHERE id = %s", (transaction_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return row


@router.patch("/{transaction_id}")
def update_transaction(transaction_id: int, payload: TransactionUpdate) -> dict[str, Any]:
    values = _payload_values(payload)
    if not values:
        return get_transaction(transaction_id)

    assignments = [sql.SQL("{} = %s").format(sql.Identifier(key)) for key in values]
    params = list(values.values()) + [transaction_id]
    statement = sql.SQL("UPDATE transactions SET {}, updated_at = now() WHERE id = %s RETURNING *").format(
        sql.SQL(", ").join(assignments)
    )
    with get_connection() as conn:
        row = conn.execute(statement, params).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return row


@router.delete("/{transaction_id}", status_code=204)
def delete_transaction(transaction_id: int) -> None:
    with get_connection() as conn:
        result = conn.execute("DELETE FROM transactions WHERE id = %s", (transaction_id,))
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Transaction not found")


def _payload_values(payload: BaseModel) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    return payload.dict(exclude_unset=True)
