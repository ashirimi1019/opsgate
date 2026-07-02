from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from api.app.db import get_connection


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def dashboard() -> dict[str, Any]:
    with get_connection() as conn:
        counts = conn.execute(
            """
            SELECT
                (SELECT count(*) FROM companies) AS companies,
                (SELECT count(*) FROM contacts) AS contacts,
                (SELECT count(*) FROM transactions) AS transactions,
                (SELECT count(*) FROM tasks WHERE status <> 'done') AS open_tasks,
                (SELECT count(*) FROM approval_cards WHERE status = 'pending') AS pending_approvals,
                (SELECT count(*) FROM assistant_jobs WHERE status IN ('queued', 'running')) AS active_jobs
            """
        ).fetchone()
        transaction_statuses = conn.execute(
            "SELECT status, count(*) AS count FROM transactions GROUP BY status ORDER BY status"
        ).fetchall()
        recent_tasks = conn.execute(
            "SELECT id, title, status, created_at FROM tasks ORDER BY created_at DESC, id DESC LIMIT 5"
        ).fetchall()

    return {
        "counts": counts,
        "transaction_statuses": transaction_statuses,
        "recent_tasks": recent_tasks,
    }
