"""API request and response schemas.

FastAPI uses these Pydantic models to validate incoming JSON before our
workflow code runs. Invalid requests are rejected automatically with a
422 response explaining which field failed.
"""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from .models import TriageResult


class TicketCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=10, max_length=5000)
    customer_email: str = Field(
        default="customer@example.com",
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )


class DecisionCreate(BaseModel):
    decision: Literal["approve", "edit", "reject"]
    edited_reply: str | None = Field(default=None, min_length=10, max_length=5000)

    @model_validator(mode="after")
    def edited_reply_required_for_edit(self) -> "DecisionCreate":
        if self.decision == "edit" and not self.edited_reply:
            raise ValueError("edited_reply is required when decision is 'edit'.")
        return self


class TicketResponse(BaseModel):
    id: str
    subject: str
    message: str
    customer_email: str
    category: str
    priority: str
    confidence: float
    reason: str
    knowledge_sources: list[str]
    draft_reply: str
    status: str
    created_at: str

    @classmethod
    def from_result(cls, result: TriageResult) -> "TicketResponse":
        return cls(
            id=result.ticket.id,
            subject=result.ticket.subject,
            message=result.ticket.message,
            customer_email=result.ticket.customer_email,
            category=result.classification.category,
            priority=result.classification.priority,
            confidence=result.classification.confidence,
            reason=result.classification.reason,
            knowledge_sources=result.knowledge_sources,
            draft_reply=result.draft_reply,
            status=result.status,
            created_at=result.ticket.created_at,
        )
