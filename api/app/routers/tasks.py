from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from psycopg import sql

from api.app.db import get_connection


router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    title: str
    company_id: int | None = None
    contact_id: int | None = None
    transaction_id: int | None = None
    status: str = "open"
    due_at: str | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    company_id: int | None = None
    contact_id: int | None = None
    transaction_id: int | None = None
    status: str | None = None
    due_at: str | None = None


@router.get("")
def list_tasks(status: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM tasks"
    params: tuple[Any, ...] = ()
    if status is not None:
        query += " WHERE status = %s"
        params = (status,)
    query += " ORDER BY created_at DESC, id DESC"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


@router.post("", status_code=201)
def create_task(payload: TaskCreate) -> dict[str, Any]:
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO tasks (company_id, contact_id, transaction_id, title, status, due_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
            """,
            (
                payload.company_id,
                payload.contact_id,
                payload.transaction_id,
                payload.title,
                payload.status,
                payload.due_at,
            ),
        ).fetchone()


@router.get("/{task_id}")
def get_task(task_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = %s", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return row


@router.patch("/{task_id}")
def update_task(task_id: int, payload: TaskUpdate) -> dict[str, Any]:
    values = _payload_values(payload)
    if not values:
        return get_task(task_id)

    assignments = [sql.SQL("{} = %s").format(sql.Identifier(key)) for key in values]
    params = list(values.values()) + [task_id]
    statement = sql.SQL("UPDATE tasks SET {}, updated_at = now() WHERE id = %s RETURNING *").format(
        sql.SQL(", ").join(assignments)
    )
    with get_connection() as conn:
        row = conn.execute(statement, params).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return row


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    with get_connection() as conn:
        result = conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")


def _payload_values(payload: BaseModel) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)
    return payload.dict(exclude_unset=True)
