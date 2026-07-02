from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from psycopg import sql

from api.app.db import get_connection


router = APIRouter(prefix="/contacts", tags=["contacts"])


class ContactCreate(BaseModel):
    company_id: int
    name: str
    email: str
    role: str | None = None


class ContactUpdate(BaseModel):
    company_id: int | None = None
    name: str | None = None
    email: str | None = None
    role: str | None = None


@router.get("")
def list_contacts(company_id: int | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM contacts"
    params: tuple[Any, ...] = ()
    if company_id is not None:
        query += " WHERE company_id = %s"
        params = (company_id,)
    query += " ORDER BY name"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


@router.post("", status_code=201)
def create_contact(payload: ContactCreate) -> dict[str, Any]:
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO contacts (company_id, name, email, role)
            VALUES (%s, %s, %s, %s)
            RETURNING *
            """,
            (payload.company_id, payload.name, payload.email, payload.role),
        ).fetchone()


@router.get("/{contact_id}")
def get_contact(contact_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM contacts WHERE id = %s", (contact_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return row


@router.patch("/{contact_id}")
def update_contact(contact_id: int, payload: ContactUpdate) -> dict[str, Any]:
    values = _payload_values(payload)
    if not values:
        return get_contact(contact_id)

    assignments = [sql.SQL("{} = %s").format(sql.Identifier(key)) for key in values]
    params = list(values.values()) + [contact_id]
    statement = sql.SQL("UPDATE contacts SET {}, updated_at = now() WHERE id = %s RETURNING *").format(
        sql.SQL(", ").join(assignments)
    )
    with get_connection() as conn:
        row = conn.execute(statement, params).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return row


@router.delete("/{contact_id}", status_code=204)
def delete_contact(contact_id: int) -> None:
    with get_connection() as conn:
        result = conn.execute("DELETE FROM contacts WHERE id = %s", (contact_id,))
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Contact not found")


def _payload_values(payload: BaseModel) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    return payload.dict(exclude_unset=True)
