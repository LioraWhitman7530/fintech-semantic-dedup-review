"""Runnable payment review example."""

from decimal import Decimal

from duplicate_review import PaymentEvent, decide_review
from infrai_client import InfraiClient


def main() -> None:
    event = PaymentEvent("pay_2026_001", "Northwind Coffee", Decimal("18.40"), "USD", "2026-10-25T09:10:00Z", "receipt-441")
    client = InfraiClient()
    embedding = client.embedding(event.search_text())
    client.upsert("payment-events", event.event_id, embedding, {"event_id": event.event_id, "currency": event.currency})
    candidates = client.query("payment-events", embedding)
    decision = decide_review(event, candidates)
    print({"event_id": event.event_id, "action": decision.action, "matched_event_id": decision.matched_event_id, "reason": decision.reason})


if __name__ == "__main__":
    main()
