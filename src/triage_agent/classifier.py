"""Explainable rule-based classifier for MVP v0.1.

This is deliberately transparent: every decision can be traced to matched
keywords. In v0.2 this module is replaced by an LLM returning the same
Classification structure through structured outputs, so the rest of the
workflow does not change.
"""

from .models import Classification, Ticket

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "billing": ["invoice", "payment", "charged", "refund", "billing", "subscription", "price"],
    "account_access": ["login", "log in", "password", "locked", "sign in", "otp", "account access"],
    "technical_issue": ["error", "crash", "bug", "not working", "broken", "failed", "timeout", "500"],
    "feature_request": ["feature", "add support", "would be nice", "request", "integration"],
    "general_question": ["how do i", "how to", "question", "help", "guide"],
}

URGENT_WORDS = ["urgent", "immediately", "production down", "cannot work", "blocked", "asap"]
HIGH_WORDS = ["charged twice", "locked out", "payment failed", "data loss", "security"]


def classify(ticket: Ticket) -> Classification:
    text = ticket.text
    scores: dict[str, int] = {}
    matched: dict[str, list[str]] = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = [word for word in keywords if word in text]
        scores[category] = len(hits)
        matched[category] = hits

    category = max(scores, key=lambda name: scores[name])
    best_score = scores[category]

    if best_score == 0:
        category = "general_question"
        confidence = 0.35
        reason = "No category keywords matched; routed for human review."
    else:
        confidence = min(0.55 + (0.15 * best_score), 0.95)
        reason = f"Matched keywords: {', '.join(matched[category])}."

    if any(word in text for word in URGENT_WORDS):
        priority = "urgent"
    elif any(word in text for word in HIGH_WORDS):
        priority = "high"
    elif category in {"billing", "account_access", "technical_issue"}:
        priority = "medium"
    else:
        priority = "low"

    return Classification(
        category=category,
        priority=priority,
        confidence=round(confidence, 2),
        reason=reason,
    )
