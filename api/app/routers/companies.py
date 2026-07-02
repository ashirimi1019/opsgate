from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from psycopg import sql

from api.app.db import get_connection


router = APIRouter(prefix="/companies", tags=["companies"])


class CompanyCreate(BaseModel):
    name: str
    website: str | None = None
    notes: str | None = None


class CompanyUpdate(BaseModel):
    name: str | None = None
    website: str | None = None
    notes: str | None = None


@router.get("")
def list_companies() -> list[dict[str, Any]]:
    with get_connection() as conn:
        return conn.execute("SELECT * FROM companies ORDER BY name").fetchall()


@router.post("", status_code=201)
def create_company(payload: CompanyCreate) -> dict[str, Any]:
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO companies (name, website, notes)
            VALUES (%s, %s, %s)
            RETURNING *
            """,
            (payload.name, payload.website, payload.notes),
        ).fetchone()


@router.get("/{company_id}")
def get_company(company_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM companies WHERE id = %s", (company_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return row


@router.patch("/{company_id}")
def update_company(company_id: int, payload: CompanyUpdate) -> dict[str, Any]:
    values = _payload_values(payload)
    if not values:
        return get_company(company_id)

    assignments = [sql.SQL("{} = %s").format(sql.Identifier(key)) for key in values]
    params = list(values.values()) + [company_id]
    statement = sql.SQL("UPDATE companies SET {}, updated_at = now() WHERE id = %s RETURNING *").format(
        sql.SQL(", ").join(assignments)
    )
    with get_connection() as conn:
        row = conn.execute(statement, params).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return row


@router.delete("/{company_id}", status_code=204)
def delete_company(company_id: int) -> None:
    with get_connection() as conn:
        result = conn.execute("DELETE FROM companies WHERE id = %s", (company_id,))
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Company not found")


def _payload_values(payload: BaseModel) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    return payload.dict(exclude_unset=True)
