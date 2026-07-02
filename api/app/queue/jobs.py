from __future__ import annotations

from typing import Any

from psycopg.types.json import Jsonb

from api.app.db import get_connection


def enqueue_job(job_type: str, payload: dict[str, Any]) -> int:
    with get_connection() as conn:
        return conn.execute(
            "INSERT INTO assistant_jobs (job_type, payload) VALUES (%s, %s) RETURNING id",
            (job_type, Jsonb(payload)),
        ).fetchone()["id"]


def claim_next_job() -> dict[str, Any] | None:
    with get_connection() as conn:
        return conn.execute(
            """
            UPDATE assistant_jobs
            SET status = 'running', attempts = attempts + 1, locked_at = now(), updated_at = now()
            WHERE id = (
                SELECT id
                FROM assistant_jobs
                WHERE status = 'queued'
                ORDER BY created_at, id
                FOR UPDATE SKIP LOCKED
                LIMIT 1
            )
            RETURNING *
            """
        ).fetchone()


def complete_job(job_id: int, result: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE assistant_jobs
            SET status = 'succeeded', payload = payload || %s, updated_at = now()
            WHERE id = %s
            """,
            (Jsonb({"result": result}), job_id),
        )
