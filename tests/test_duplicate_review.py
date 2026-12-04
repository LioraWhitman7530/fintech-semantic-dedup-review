from decimal import Decimal

from src.duplicate_review import PaymentEvent, decide_review


def test_same_currency_high_score_is_held_for_review():
    event = PaymentEvent("new-1", "Cafe", Decimal("12.00"), "USD", "2026-10-25T09:00:00Z", "r-1")
    result = decide_review(event, [{"score": 0.94, "metadata": {"event_id": "old-7", "currency": "USD"}}])
    assert result.action == "hold_for_review"
    assert result.matched_event_id == "old-7"
