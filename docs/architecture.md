# Architecture Notes

## v0.1 design

The workflow is split into small modules with stable interfaces:

- `models.py` - Ticket, Classification, and TriageResult data structures
- `classifier.py` - category/priority decision with confidence and reason
- `knowledge_base.py` - search over support guidance articles
- `draft.py` - reply drafting grounded in retrieved guidance
- `service.py` - orchestrates classify -> search -> draft -> human decision
- `audit.py` - append-only JSON Lines audit log
- `cli.py` - command-line demo

## Why rule-based first

The classifier and search are intentionally transparent placeholders. They prove the complete workflow, approval control, audit trail, tests, and evaluation before any model is involved. The LLM version replaces the inside of `classifier.py` (structured JSON output) and `knowledge_base.py` (embedding search) without changing the workflow around them. The rule-based version also remains a baseline to compare LLM accuracy, latency, and cost against.

## Safety decisions

- No customer-facing reply is sent without a human decision.
- Low-confidence tickets are routed as general questions for human review.
- Knowledge-base guidance says never to ask for passwords or one-time passcodes.
- Every triage and human decision is written to the audit log.

## To decide in later versions

- LLM provider, structured-output schema, retry/timeout policy
- Embedding model and vector store
- Authentication and role permissions for reviewers
- Deployment platform and cost limits

## v0.2 API layer

- `api.py` - FastAPI app factory and endpoints; contains no triage logic, it delegates to `TriageService`.
- `schemas.py` - Pydantic request/response models; invalid input is rejected with 422 before the workflow runs.
- `repository.py` - in-memory ticket store behind add/get/list; PostgreSQL replaces it in v0.3.
- Decision conflicts return 409 so a ticket can never be approved and rejected by two reviewers.
- CORS allows the future React dev server (port 5173) to call the API.
- Tests inject a temporary audit log through the app factory, keeping test data isolated.

## v0.3 database and Docker layer

- `db_models.py` defines `tickets` and `audit_events` tables; audit events reference tickets with a foreign key, so the API saves the ticket row before recording its triage event.
- `db.py` builds the SQLAlchemy engine from `DATABASE_URL`: PostgreSQL in Docker Compose, SQLite file locally.
- `SqlTicketRepository` and `DbAuditLog` implement the same interfaces as the in-memory/file versions, so endpoints and workflow code stayed unchanged.
- Alembic migration `0001` creates the schema; the API container runs `alembic upgrade head` before starting Uvicorn.
- Docker Compose runs PostgreSQL with a healthcheck and a named volume (`pgdata`); the API waits for the database to be healthy.
- Indexes on category, priority, status, and audit ticket_id keep common filters fast as data grows.
