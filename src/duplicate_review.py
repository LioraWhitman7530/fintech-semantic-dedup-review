"""Near-duplicate review for payment events."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class PaymentEvent:
    event_id: str
    merchant: str
    amount: Decimal
    currency: str
    occurred_at: str
    reference: str

    def search_text(self) -> str:
        return (
            f"merchant {self.merchant}; amount {self.amount}; currency {self.currency}; "
            f"occurred {self.occurred_at}; reference {self.reference}"
        )


@dataclass(frozen=True)
class ReviewDecision:
    action: str
    matched_event_id: str | None
    reason: str


def decide_review(event: PaymentEvent, candidates: list[dict[str, Any]], threshold: float = 0.90) -> ReviewDecision:
    """Turn a ranked vector result into an auditable, risk-sensitive action."""
    for candidate in candidates:
        score = float(candidate.get("score", 0.0))
        metadata = candidate.get("metadata") or {}
        candidate_id = metadata.get("event_id")
        same_currency = metadata.get("currency") == event.currency
        if candidate_id and score >= threshold and same_currency:
            return ReviewDecision("hold_for_review", str(candidate_id), f"semantic score {score:.2f}")
    return ReviewDecision("settle", None, "no same-currency near duplicate above threshold")
