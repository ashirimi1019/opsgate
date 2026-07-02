from __future__ import annotations

from api.app.rag.pricing import suggest_price


def test_pricing_refuses_when_no_sources_exist():
    result = suggest_price("laptop lot", [])

    assert result["status"] == "refused"
    assert result["citations"] == []
    assert "No comparable source" in result["answer"]


def test_pricing_returns_citation_backed_suggestion():
    result = suggest_price(
        "laptop lot",
        [
            {"source_id": "sale-1", "title": "Acme laptop batch", "price_cents": 120000},
            {"source_id": "sale-2", "title": "Globex laptop batch", "price_cents": 100000},
        ],
    )

    assert result["status"] == "ok"
    assert result["suggested_price_cents"] == 110000
    assert result["citations"] == [
        {"source_id": "sale-1", "title": "Acme laptop batch"},
        {"source_id": "sale-2", "title": "Globex laptop batch"},
    ]
