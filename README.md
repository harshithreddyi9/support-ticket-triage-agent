# Support Ticket Triage Agent

An AI workflow that reads incoming support tickets, classifies them, searches a knowledge base, drafts a reply, and waits for human approval before anything is sent.

**Status:** v0.3 working locally (31 December 2026) - core workflow, FastAPI backend, and database persistence with Docker Compose for PostgreSQL. The classifier and search are transparent rule-based placeholders with the same interfaces the LLM version will use, so every decision is explainable and testable before model integration.

## Problem

Support teams spend hours sorting tickets and writing repetitive first replies. Automation helps only if it is structured, auditable, and keeps a human in control of customer-facing messages.

## Working now

- [x] Submit a ticket through the CLI or `POST /tickets`
- [x] Classify category and priority with confidence and a human-readable reason
- [x] Search local knowledge-base articles for relevant guidance
- [x] Draft a reply grounded in the retrieved guidance
- [x] Human approve, edit, or reject before sending
- [x] Append-only audit log, readable per ticket through the API
- [x] FastAPI backend with validated requests and interactive docs
- [x] Labelled sample tickets with an evaluation script
- [x] PostgreSQL-ready storage with SQLAlchemy, Alembic migrations, and Docker Compose
- [x] Tickets and audit events survive server restarts
- [x] 13 unit/API/database tests covering classification, workflow, validation, conflicts, audit, and persistence

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Service health and version |
| POST | `/tickets` | Submit and triage a ticket (201) |
| GET | `/tickets` | List tickets, optional `?status=` filter |
| GET | `/tickets/{id}` | Fetch one ticket (404 if missing) |
| POST | `/tickets/{id}/decision` | Approve, edit, or reject (409 if already decided) |
| GET | `/tickets/{id}/audit` | Audit events for one ticket |
| GET | `/docs` | Interactive OpenAPI documentation |

## Setup and run

### Option A: Docker Compose (API + PostgreSQL)

```bash
cd support-ticket-triage-agent
cp .env.example .env   # then change POSTGRES_PASSWORD
docker compose up --build
```

This starts PostgreSQL, runs Alembic migrations, and serves the API on port 8000. Ticket data persists in the `pgdata` volume.

### Option B: Local Python (SQLite fallback)

```bash
cd support-ticket-triage-agent
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/uvicorn triage_agent.api:app --reload
```

Without `DATABASE_URL`, local development uses a SQLite file at `data/triage.db`, so no database server is needed to try the project. Set `DATABASE_URL` to a PostgreSQL URL to use Postgres outside Docker.

Open http://127.0.0.1:8000/docs and try `POST /tickets`:

```json
{
  "subject": "Cannot login",
  "message": "My password is not accepted and I am locked out of my account.",
  "customer_email": "customer@example.com"
}
```

Or use curl:

```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H 'Content-Type: application/json' \
  -d '{"subject":"Charged twice","message":"I was charged twice and need a refund."}'
```

CLI demo (no server needed):

```bash
PYTHONPATH=src .venv/bin/python -m triage_agent.cli --decision approve
```

## Run tests and evaluation

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python evaluation/evaluate.py
```

## Current measured results

- Tests: 13 passing (classification, workflow, API, validation, decision conflict, audit, database persistence across restarts)
- Migration check: Alembic `upgrade head` creates `tickets` and `audit_events` tables
- Sample evaluation: category accuracy 12/12, priority accuracy 12/12 on the initial labelled set. This is a small, self-authored sanity set, not a production claim; it will expand to at least 30 harder tickets before v1.0.

## Next versions

- [ ] v0.4: LLM classification with structured outputs, validation, retry/timeout handling
- [ ] v0.5: Embedding search over the knowledge base with citations
- [ ] v0.6: React review interface for approve/edit/reject
- [ ] v1.0: Public deployment, expanded evaluation, demo walkthrough

## Workflow

```text
Ticket -> classify -> knowledge-base search -> draft reply
       -> human approval -> send / save -> audit log
```

## Project structure

```text
src/triage_agent/   Models, classifier, search, drafting, audit, workflow,
                    API schemas, repositories, DB models, FastAPI app, CLI
migrations/         Alembic database migrations
Dockerfile          API container image
docker-compose.yml  API + PostgreSQL services with persistent volume
knowledge_base/     Support guidance articles used for grounded drafts
data/               Labelled sample tickets
evaluation/         Accuracy measurement script and plan
tests/              Unit and API tests
docs/               Architecture and code-understanding guides
```

## Limitations

- Keyword classification will miss paraphrases that an LLM would catch.
- Knowledge-base search is keyword scoring, not semantic retrieval yet.
- Drafts are template-based until LLM generation is integrated.
- Docker Compose is provided for PostgreSQL; local runs without Docker use SQLite through the same SQLAlchemy models.
- No authentication, web UI, or public deployment yet.
