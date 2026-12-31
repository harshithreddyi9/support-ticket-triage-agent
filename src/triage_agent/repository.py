"""Ticket storage.

TicketRepository is the in-memory store used by unit tests.
SqlTicketRepository is the v0.3 database store (PostgreSQL in Docker,
SQLite locally). Both expose add/get/list/update, so API code does not
care which one it is using.
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from .db_models import TicketRecord
from .models import Classification, Ticket, TriageResult


class TicketRepository:
    """In-memory store: fast, but data disappears on restart."""

    def __init__(self) -> None:
        self._tickets: dict[str, TriageResult] = {}

    def add(self, result: TriageResult) -> TriageResult:
        self._tickets[result.ticket.id] = result
        return result

    def update(self, result: TriageResult) -> TriageResult:
        self._tickets[result.ticket.id] = result
        return result

    def get(self, ticket_id: str) -> TriageResult | None:
        return self._tickets.get(ticket_id)

    def list(self, status: str | None = None) -> list[TriageResult]:
        results = list(self._tickets.values())
        if status:
            results = [result for result in results if result.status == status]
        return sorted(results, key=lambda result: result.ticket.created_at, reverse=True)


def _to_record(result: TriageResult) -> TicketRecord:
    return TicketRecord(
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
        created_at=datetime.fromisoformat(result.ticket.created_at),
    )


def _to_result(record: TicketRecord) -> TriageResult:
    ticket = Ticket(
        subject=record.subject,
        message=record.message,
        customer_email=record.customer_email,
        id=record.id,
        status=record.status,
        created_at=record.created_at.isoformat(),
    )
    return TriageResult(
        ticket=ticket,
        classification=Classification(
            category=record.category,
            priority=record.priority,
            confidence=record.confidence,
            reason=record.reason,
        ),
        knowledge_sources=list(record.knowledge_sources or []),
        draft_reply=record.draft_reply,
        status=record.status,
    )


class SqlTicketRepository:
    """Database store: tickets survive server restarts."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self.session_factory = session_factory

    def add(self, result: TriageResult) -> TriageResult:
        with self.session_factory() as session:
            session.add(_to_record(result))
            session.commit()
        return result

    def update(self, result: TriageResult) -> TriageResult:
        with self.session_factory() as session:
            record = session.get(TicketRecord, result.ticket.id)
            if record is None:
                session.add(_to_record(result))
            else:
                record.draft_reply = result.draft_reply
                record.status = result.status
                record.category = result.classification.category
                record.priority = result.classification.priority
                record.confidence = result.classification.confidence
                record.reason = result.classification.reason
                record.knowledge_sources = result.knowledge_sources
            session.commit()
        return result

    def get(self, ticket_id: str) -> TriageResult | None:
        with self.session_factory() as session:
            record = session.get(TicketRecord, ticket_id)
            return _to_result(record) if record else None

    def list(self, status: str | None = None) -> list[TriageResult]:
        with self.session_factory() as session:
            query = select(TicketRecord).order_by(TicketRecord.created_at.desc())
            if status:
                query = query.where(TicketRecord.status == status)
            return [_to_result(record) for record in session.scalars(query).all()]
