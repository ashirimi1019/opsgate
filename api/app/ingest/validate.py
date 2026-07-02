from __future__ import annotations

import re
from decimal import Decimal, ROUND_HALF_UP

from pydantic import BaseModel, Field


TOTAL_RE = re.compile(
    r"(?i)(grand\s+total|amount\s+due|total\s+due|invoice\s+total|total)\s*:?\s*\$?\s*([0-9][0-9,]*(?:\.[0-9]{2})?)"
)


class ExtractionResult(BaseModel):
    amount: Decimal
    confidence: Decimal = Field(ge=Decimal("0"), le=Decimal("1"))
    source: str = "model"
    notes: list[str] = Field(default_factory=list)


def validate_invoice_amount(raw_text: str, result: ExtractionResult) -> ExtractionResult:
    labeled_total = find_labeled_total(raw_text)
    if labeled_total is None:
        return result

    if result.amount == Decimal("0"):
        return result.model_copy(
            update={"amount": labeled_total, "confidence": Decimal("0.55"), "source": "labeled_total"}
        )

    delta = abs(result.amount - labeled_total)
    threshold = (labeled_total * Decimal("0.01")).copy_abs()
    if delta > threshold:
        return result.model_copy(
            update={
                "amount": labeled_total,
                "confidence": min(result.confidence, Decimal("0.55")),
                "source": "labeled_total",
                "notes": result.notes
                + [f"overrode model amount {result.amount} with labeled total {labeled_total}"],
            }
        )
    return result


def find_labeled_total(raw_text: str) -> Decimal | None:
    matches = TOTAL_RE.findall(raw_text)
    if not matches:
        return None
    value = matches[-1][1].replace(",", "")
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
