# Understand v0.3 - PostgreSQL and Docker Through This Project

## The problem v0.3 solves

In v0.2 tickets lived in a Python dictionary. Restart the server and every ticket disappeared. Real products store data in a database so it survives restarts, crashes, and deployments.

## Concepts, where they appear

1. **Tables, rows, columns** (`db_models.py`)
   - `tickets` table: one row per ticket, columns for subject, category, priority, status, draft, and timestamps.
   - `audit_events` table: one row per event, linked to a ticket.

2. **Primary key and foreign key**
   - `tickets.id` uniquely identifies each ticket.
   - `audit_events.ticket_id` points at a ticket, so audit rows cannot exist for tickets that do not exist. That is why the API saves the ticket before recording its triage event.

3. **SQL operations behind the repository** (`repository.py`)
   - `add` = INSERT a ticket row
   - `get` = SELECT one row by id
   - `list` = SELECT rows, optionally WHERE status matches, newest first
   - `update` = UPDATE draft/status after a human decision

4. **ORM (SQLAlchemy)**
   - Python classes map to tables; SQLAlchemy generates the SQL.
   - The same code runs on PostgreSQL in Docker and SQLite locally.

5. **Migrations (Alembic)**
   - Migration `0001` creates the tables. Future schema changes become new migrations instead of manual database edits, so every environment upgrades the same way.

6. **Environment variables**
   - `DATABASE_URL` tells the app where the database is. Secrets stay out of code; `.env.example` shows the shape without real values.

7. **Docker and Compose**
   - `Dockerfile` packages the API into an image.
   - `docker-compose.yml` runs two containers: `api` and `db` (PostgreSQL).
   - The `pgdata` volume keeps database files alive when containers restart.
   - The healthcheck makes the API wait until PostgreSQL is actually ready.

## Run it

With Docker:

```bash
cp .env.example .env
docker compose up --build
```

Without Docker, the API falls back to a local SQLite file:

```bash
PYTHONPATH=src .venv/bin/uvicorn triage_agent.api:app --reload
```

## Check your understanding

1. Why did tickets disappear on restart in v0.2, and what changed?
2. What does the foreign key between audit_events and tickets prevent?
3. Which SQL operation runs when a reviewer approves a ticket?
4. Why do we use migrations instead of creating tables by hand?
5. What happens to data if the db container restarts but the volume remains?

## Your first database change

Add an `assigned_to` column to tickets through a new Alembic migration, expose it in the API response, and add a test. Run migrations and the full suite before calling it done.
