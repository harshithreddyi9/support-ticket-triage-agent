# Build Roadmap

Project-first learning: each version adds one real layer, and the Python/backend/AI concepts are learned by building that layer.

## v0.1 - Working core workflow (done locally, 31 Dec 2026)
- [x] Ticket, classification, and result models
- [x] Explainable rule-based category/priority classifier
- [x] Knowledge-base keyword search
- [x] Grounded draft generation
- [x] Human approve/edit/reject
- [x] Audit log
- [x] CLI demo, unit tests, evaluation script

## v0.2 - FastAPI backend (done locally, 31 Dec 2026)
- [x] FastAPI project structure and health endpoint
- [x] POST /tickets to submit and triage a ticket
- [x] GET /tickets and GET /tickets/{id}
- [x] POST /tickets/{id}/decision for approve/edit/reject
- [x] GET /tickets/{id}/audit for the per-ticket audit trail
- [x] Request validation, 404/409/422 handling, CORS for the future React app
- [x] API tests (11 tests total passing) and live server smoke test

## v0.3 - PostgreSQL + Docker (done locally, 31 Dec 2026)
- [x] Ticket and audit-event tables with foreign key and indexes
- [x] SQLAlchemy models and Alembic migration 0001
- [x] Database repository and DB audit log behind the same interfaces
- [x] Dockerfile and Docker Compose for API + PostgreSQL with healthcheck and volume
- [x] Persistence verified across app/server restarts (SQLite locally; PostgreSQL via Compose)
- [x] 13 tests passing

## v0.4 - LLM structured outputs
- [ ] LLM classifier returning category, priority, confidence, reason as validated JSON
- [ ] Retry/timeout handling for malformed or failed responses
- [ ] Rule-based classifier kept as fallback and comparison baseline
- [ ] Latency and cost recorded per ticket

## v0.5 - Semantic knowledge search
- [ ] Embeddings for knowledge-base articles
- [ ] Vector search with source citations in drafts
- [ ] Retrieval evaluation

## v0.6 - React review interface
- [ ] Ticket list and detail screens
- [ ] Classification, sources, and draft review
- [ ] Approve/edit/reject actions with audit history

## v1.0 - Ship it
- [ ] Public deployment with demo link
- [ ] At least 30 labelled evaluation tickets with reported accuracy
- [ ] README screenshots, architecture diagram, limitations
- [ ] Two-minute demo walkthrough
