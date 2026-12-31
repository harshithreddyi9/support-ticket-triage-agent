"""The triage workflow: classify -> search -> draft -> human approval."""

from pathlib import Path

from .audit import AuditLog
from .classifier import classify
from .draft import create_draft
from .knowledge_base import KnowledgeBase
from .models import Ticket, TriageResult


class TriageService:
    def __init__(
        self,
        knowledge_base_folder: Path,
        audit_path: Path | None = None,
        audit=None,
    ) -> None:
        self.knowledge_base = KnowledgeBase(knowledge_base_folder)
        if audit is not None:
            self.audit = audit
        elif audit_path is not None:
            self.audit = AuditLog(audit_path)
        else:
            raise ValueError("Provide either audit_path or an audit log object.")

    def record_triage(self, result: TriageResult) -> None:
        """Write the triage audit event.

        Kept separate so the API can save the ticket row first; the
        audit_events table has a foreign key to tickets.
        """
        self.audit.record(
            "ticket_triaged",
            {
                "ticket_id": result.ticket.id,
                "category": result.classification.category,
                "priority": result.classification.priority,
                "confidence": result.classification.confidence,
                "sources": result.knowledge_sources,
                "status": result.status,
            },
        )

    def triage(self, ticket: Ticket, record_audit: bool = True) -> TriageResult:
        classification = classify(ticket)
        articles = self.knowledge_base.search(ticket.text)
        draft = create_draft(ticket, classification, articles)

        result = TriageResult(
            ticket=ticket,
            classification=classification,
            knowledge_sources=[article.title for article in articles],
            draft_reply=draft,
        )

        if record_audit:
            self.record_triage(result)
        return result

    def decide(self, result: TriageResult, decision: str, edited_reply: str | None = None) -> TriageResult:
        if decision not in {"approve", "edit", "reject"}:
            raise ValueError("Decision must be approve, edit, or reject.")

        if decision == "approve":
            result.status = "approved"
        elif decision == "edit":
            if not edited_reply:
                raise ValueError("An edited reply is required for the edit decision.")
            result.draft_reply = edited_reply
            result.status = "approved_after_edit"
        else:
            result.status = "rejected"

        result.ticket.status = result.status
        self.audit.record(
            "human_decision",
            {"ticket_id": result.ticket.id, "decision": decision, "status": result.status},
        )
        return result
