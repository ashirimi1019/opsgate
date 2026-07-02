from __future__ import annotations

from decimal import Decimal

from api.app.ingest.validate import ExtractionResult, validate_invoice_amount


def test_labeled_total_overrides_line_item_amount_and_lowers_confidence():
    raw_text = """
    Widget refresh      $125.00
    Support plan        $75.00
    Grand Total:        $200.00
    """
    result = validate_invoice_amount(
        raw_text,
        ExtractionResult(amount=Decimal("125.00"), confidence=0.91),
    )

    assert result.amount == Decimal("200.00")
    assert result.confidence < Decimal("0.91")
    assert result.source == "labeled_total"


def test_footer_total_beats_larger_visible_line_item_when_disagreement_exceeds_one_percent():
    raw_text = """
    Hardware bundle     $1,500.00
    Discount            -$500.00
    Amount Due:         $1,000.00
    """
    result = validate_invoice_amount(
        raw_text,
        ExtractionResult(amount=Decimal("1500.00"), confidence=0.88),
    )

    assert result.amount == Decimal("1000.00")
    assert result.confidence == Decimal("0.55")
    assert "overrode model amount" in result.notes[0]


def test_matching_total_preserves_model_amount_and_confidence():
    raw_text = "Subtotal $40.00\nTotal Due: $40.00"
    result = validate_invoice_amount(
        raw_text,
        ExtractionResult(amount=Decimal("40.00"), confidence=0.72),
    )

    assert result.amount == Decimal("40.00")
    assert result.confidence == Decimal("0.72")
    assert result.source == "model"
