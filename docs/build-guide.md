# How We Build This Project

We build one working layer at a time. Every version must run, pass tests, and be explainable before the next layer starts. Concepts are learned inside the layer that needs them.

## The build loop for every version

1. **Run it** - start the current version and use it like a real user.
2. **Read it** - walk through the new files and name what each one does.
3. **Change one small thing yourself** - a new category, endpoint, field, or test.
4. **Test it** - run the full test suite and evaluation.
5. **Explain it** - answer the check questions without looking at the code.
6. **Record it** - update README/roadmap only with what actually works.

## Version plan

### v0.1 Core workflow - DONE
Python models, rule-based classification, knowledge-base search, grounded drafts, human approval, audit log, CLI, tests, evaluation.
You learn: classes, dataclasses, dictionaries, loops, conditions, file reading, f-strings, unit tests.

### v0.2 FastAPI backend - DONE
HTTP endpoints for tickets, decisions, and audit; Pydantic validation; 404/409/422 handling; interactive docs.
You learn: HTTP methods, status codes, JSON, request/response schemas, API testing.

### v0.3 PostgreSQL + Docker Compose - NEXT
Replace in-memory storage with database tables for tickets and audit events. Run API + database together with Docker Compose.
You learn: SQL tables, INSERT/SELECT/UPDATE, primary keys, SQLAlchemy, environment variables, Docker, containers, volumes.
Done when: tickets survive a server restart and tests pass against the database.

### v0.4 LLM classification
Replace keyword rules with an LLM that returns category, priority, confidence, and reason as validated JSON. Keep rules as fallback. Add retry, timeout, latency, and cost tracking.
You learn: LLM APIs, prompting, structured outputs, JSON validation, error handling, API keys and secrets.
Done when: LLM and rule-based accuracy are compared on the same evaluation set.

### v0.5 Semantic knowledge search
Convert knowledge-base articles into embeddings, retrieve by meaning instead of keywords, and cite sources in drafts.
You learn: embeddings, vector search, retrieval quality, RAG basics.
Done when: paraphrased questions retrieve the right policy and drafts cite it.

### v0.6 React review interface
Ticket list, ticket detail, classification and sources, draft editor, approve/edit/reject buttons, audit history.
You learn: React components, state, forms, calling APIs from the browser, loading/error states.
Done when: a reviewer can complete the whole workflow in the browser.

### v1.0 Ship it
Deploy publicly, expand evaluation to 30+ harder tickets, add screenshots and architecture diagram, record a two-minute demo, publish the GitHub repository.
You learn: deployment, environment configuration, monitoring basics, technical writing, demo storytelling.
Done when: a stranger can open the demo link, submit a ticket, review the draft, and read measured results in the README.

## Rules

- No layer is "done" because code exists; it is done when it runs, tests pass, and Ant can explain it.
- Metrics are reported only from real evaluation runs.
- Secrets never go in code or Git; they live in environment variables.
- If a layer gets stuck, shrink it rather than skipping understanding.
