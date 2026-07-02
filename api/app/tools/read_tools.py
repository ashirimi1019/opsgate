from __future__ import annotations

from typing import Any

from api.app.db import get_connection


def company_brief(company_id: int) -> dict[str, Any]:
    with get_connection() as conn:
        company = conn.execute("SELECT * FROM companies WHERE id = %s", (company_id,)).fetchone()
        contacts = conn.execute("SELECT * FROM contacts WHERE company_id = %s", (company_id,)).fetchall()
        transactions = conn.execute(
            "SELECT * FROM transactions WHERE company_id = %s ORDER BY created_at DESC LIMIT 5",
            (company_id,),
        ).fetchall()
    return {
        "company": company,
        "contacts": contacts,
        "transactions": transactions,
        "citations": [{"table": "companies", "id": company_id}] if company else [],
    }


def task_queue() -> dict[str, Any]:
    with get_connection() as conn:
        tasks = conn.execute(
            "SELECT id, title, status, due_at FROM tasks WHERE status <> 'done' ORDER BY created_at DESC"
        ).fetchall()
    return {"tasks": tasks}
