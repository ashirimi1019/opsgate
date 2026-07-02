from __future__ import annotations

from typing import Any


def suggest_price(query: str, comparable_rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not comparable_rows:
        return {
            "status": "refused",
            "answer": f"No comparable source supports a price suggestion for {query}.",
            "citations": [],
        }

    prices = [int(row["price_cents"]) for row in comparable_rows]
    suggested = sum(prices) // len(prices)
    return {
        "status": "ok",
        "answer": f"Suggested price is ${suggested / 100:,.2f}, based only on cited comparables.",
        "suggested_price_cents": suggested,
        "citations": [
            {"source_id": str(row["source_id"]), "title": str(row["title"])}
            for row in comparable_rows
        ],
    }
