"""FastAPI backend for the Support Ticket Triage Agent (v0.3).

Run from the project root:
    PYTHONPATH=src .venv/bin/uvicorn triage_agent.api:app --reload

Then open http://127.0.0.1:8000/docs for interactive API documentation.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from .models import Ticket
from .audit import DbAuditLog
from .db import create_session_factory
from .repository import SqlTicketRepository, TicketRepository
from .schemas import DecisionCreate, TicketCreate, TicketResponse
from .service import TriageService

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DECIDED_STATUSES = {"approved", "approved_after_edit", "rejected"}


def create_app(
    service: TriageService | None = None,
    repository=None,
    database_url: str | None = None,
) -> FastAPI:
    app = FastAPI(
        title="Support Ticket Triage Agent",
        description="Classify tickets, draft grounded replies, and keep humans in control.",
        version="0.3.0",
    )

    # Allow the future React dev server to call this API from the browser.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    if service is None and repository is None:
        # Default v0.3 wiring: database-backed tickets and audit events.
        # DATABASE_URL points to PostgreSQL in Docker; locally it falls
        # back to a SQLite file.
        session_factory = create_session_factory(database_url)
        triage_service = TriageService(
            knowledge_base_folder=PROJECT_ROOT / "knowledge_base",
            audit=DbAuditLog(session_factory),
        )
        tickets = SqlTicketRepository(session_factory)
    else:
        triage_service = service or TriageService(
            knowledge_base_folder=PROJECT_ROOT / "knowledge_base",
            audit_path=PROJECT_ROOT / "data" / "audit_log.jsonl",
        )
        tickets = repository or TicketRepository()

    def get_ticket_or_404(ticket_id: str):
        result = tickets.get(ticket_id)
        if result is None:
            raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found.")
        return result

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": "0.3.0"}

    @app.post("/tickets", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
    def create_ticket(payload: TicketCreate) -> TicketResponse:
        ticket = Ticket(
            subject=payload.subject,
            message=payload.message,
            customer_email=payload.customer_email,
        )
        result = triage_service.triage(ticket, record_audit=False)
        tickets.add(result)
        triage_service.record_triage(result)
        return TicketResponse.from_result(result)

    @app.get("/tickets", response_model=list[TicketResponse])
    def list_tickets(status_filter: str | None = Query(default=None, alias="status")) -> list[TicketResponse]:
        return [TicketResponse.from_result(result) for result in tickets.list(status_filter)]

    @app.get("/tickets/{ticket_id}", response_model=TicketResponse)
    def get_ticket(ticket_id: str) -> TicketResponse:
        return TicketResponse.from_result(get_ticket_or_404(ticket_id))

    @app.post("/tickets/{ticket_id}/decision", response_model=TicketResponse)
    def decide_ticket(ticket_id: str, payload: DecisionCreate) -> TicketResponse:
        result = get_ticket_or_404(ticket_id)
        if result.status in DECIDED_STATUSES:
            raise HTTPException(
                status_code=409,
                detail=f"Ticket already decided with status '{result.status}'.",
            )
        try:
            updated = triage_service.decide(result, payload.decision, edited_reply=payload.edited_reply)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        tickets.update(updated)
        return TicketResponse.from_result(updated)

    @app.get("/tickets/{ticket_id}/audit")
    def ticket_audit(ticket_id: str) -> list[dict]:
        get_ticket_or_404(ticket_id)
        return [
            entry
            for entry in triage_service.audit.read_all()
            if entry.get("details", {}).get("ticket_id") == ticket_id
        ]

    return app


app = create_app()
