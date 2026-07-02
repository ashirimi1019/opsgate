from __future__ import annotations

from decimal import Decimal

from api.app.ingest.validate import ExtractionResult, validate_invoice_amount


def extract_invoice(raw_text: str, provider: str = "none") -> ExtractionResult:
    if provider not in {"none", "ollama"}:
        raise ValueError(f"Unsupported provider: {provider}")
    return validate_invoice_amount(raw_text, ExtractionResult(amount=Decimal("0"), confidence=Decimal("0.25")))
