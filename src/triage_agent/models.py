"""Data models for the support ticket triage workflow."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Ticket:
    subject: str
    message: str
    customer_email: str = "customer@example.com"
    id: str = field(default_factory=lambda: uuid4().hex[:8])
    status: str = "new"
    created_at: str = field(default_factory=utc_now)

    @property
    def text(self) -> str:
        return f"{self.subject}\n{self.message}".lower()


@dataclass
class Classification:
    category: str
    priority: str
    confidence: float
    reason: str


@dataclass
class TriageResult:
    ticket: Ticket
    classification: Classification
    knowledge_sources: list[str]
    draft_reply: str
    status: str = "awaiting_approval"
