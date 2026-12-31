# Understand v0.2 - FastAPI Through This Project

## The big idea

v0.1 proved the workflow in a CLI. v0.2 exposes the same workflow over HTTP so a frontend, another service, or a customer form can use it. The triage logic did not change; only the doorway did.

## Concepts, where they appear

1. **HTTP methods** (`api.py`)
   - `GET` reads data: `/health`, `/tickets`, `/tickets/{id}`, audit
   - `POST` creates or acts: `/tickets`, `/tickets/{id}/decision`

2. **Status codes**
   - `201` ticket created
   - `200` successful read or decision
   - `404` ticket does not exist
   - `409` conflict: ticket already decided
   - `422` invalid request body, caught by validation

3. **Pydantic schemas** (`schemas.py`)
   - `TicketCreate` rejects short subjects/messages and malformed emails before workflow code runs.
   - `DecisionCreate` only allows `approve`, `edit`, or `reject`, and requires `edited_reply` for edits.
   - `TicketResponse` controls exactly what the API returns.

4. **Path and query parameters**
   - `{ticket_id}` in the path identifies one ticket.
   - `?status=awaiting_approval` filters the list.

5. **Repository pattern** (`repository.py`)
   - Storage sits behind `add/get/list`, so PostgreSQL can replace the in-memory dictionary in v0.3 without rewriting endpoints.

6. **App factory** (`create_app`)
   - Tests build their own app with a temporary audit log, so test runs never touch real data.

7. **CORS**
   - The future React dev server on port 5173 is allowed to call this API from the browser.

## Check your understanding

1. Why does creating a ticket return 201 instead of 200?
2. What happens if you approve the same ticket twice, and which code causes it?
3. Where is an invalid email rejected: endpoint, schema, or workflow?
4. Why will tickets disappear when the server restarts, and what fixes that in v0.3?
5. Which file would you change to add a `GET /tickets/{id}/draft` endpoint?

## Your first API change

Add a `GET /stats` endpoint returning counts by status and category, with a test. Run the full suite before calling it done.
