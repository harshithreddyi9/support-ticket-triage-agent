# Backend

FastAPI service lives in `src/triage_agent/api.py`, with validation in `schemas.py`, database tables in `db_models.py`, and storage in `repository.py` (PostgreSQL in Docker, SQLite fallback locally).

Run with Docker Compose (API + PostgreSQL) from the project root:

```bash
cp .env.example .env
docker compose up --build
```

Or run locally with the SQLite fallback:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/uvicorn triage_agent.api:app --reload
```

Database migrations:

```bash
PYTHONPATH=src .venv/bin/alembic upgrade head
```

Interactive docs: http://127.0.0.1:8000/docs

Tests:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
```
