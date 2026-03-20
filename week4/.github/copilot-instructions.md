# GitHub Copilot Workspace Instructions
# Equivalent to: CLAUDE.md

This file is automatically read by GitHub Copilot Chat when you open this workspace.
It guides Copilot's understanding of the project structure, conventions, and safe workflows.

---

## Project Overview

A minimal full-stack "developer command center" built with:
- **Backend**: FastAPI + SQLAlchemy + SQLite (`backend/`)
- **Frontend**: Vanilla JS + HTML + CSS (`frontend/`) — no Node toolchain
- **Tests**: pytest (`backend/tests/`)
- **Formatting/Lint**: black + ruff (via pre-commit)
- **Task runner**: `make` (see `Makefile`)

---

## Directory Layout

```
week4/
├── backend/
│   └── app/
│       ├── main.py          # FastAPI app entrypoint, mounts routers
│       ├── db.py            # SQLAlchemy engine, session factory, seed logic
│       ├── models.py        # ORM models: Note, ActionItem
│       ├── schemas.py       # Pydantic schemas: *Create, *Read, *Update
│       ├── routers/
│       │   ├── notes.py         # GET/POST/PUT/DELETE /notes/...
│       │   └── action_items.py  # GET/POST/PUT /action-items/...
│       └── services/
│           └── extract.py   # Pure-function extraction logic (no DB access)
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── data/
│   ├── seed.sql             # Initial seed data (runs once on first DB creation)
│   └── app.db               # SQLite database (gitignored)
├── docs/
│   ├── TASKS.md             # Outstanding development tasks
│   └── API.md               # Auto-maintained API documentation (DocsAgent output)
├── tests/                   # All tests live under backend/tests/
└── Makefile
```

---

## How to Run

```bash
# From week4/ directory
make run          # Start dev server at http://localhost:8000
make test         # Run all tests (PYTHONPATH=. pytest -q backend/tests)
make format       # black . && ruff check . --fix
make lint         # ruff check .
make seed         # Re-apply seed (only seeds if DB doesn't exist)
```

API docs: `http://localhost:8000/docs`
OpenAPI JSON: `http://localhost:8000/openapi.json`

---

## Architecture Rules (enforced by GuardAgent)

1. **Routers are routing-only**: No business logic in `routers/`. Routers call services or query the DB directly only for simple CRUD. Complex logic belongs in `services/`.
2. **Services are stateless and pure**: `services/` functions must NOT import from `routers/` or access `db.py` directly. They receive plain data (strings, dicts) and return plain data.
3. **No cross-router imports**: `routers/notes.py` must NOT import from `routers/action_items.py` and vice versa.
4. **Schemas must have validation**: All `*Create` and `*Update` schemas must have at least `min_length` constraints on string fields. Never accept empty strings silently.
5. **Tests are required**: Every new endpoint or service function must have at least one test. Both happy-path and 404/400 cases must be covered.
6. **No raw SQL in routers**: Use SQLAlchemy ORM (`select()`, `db.get()`, `db.add()`). Raw `text()` is allowed only in `db.py` for seeding.

---

## Style and Safety Guardrails

### Safe commands (always allowed)
```bash
make test
make lint
make format
git status
git diff
```

### Commands requiring caution
```bash
make run          # Starts a server — kill with Ctrl+C
rm data/app.db    # Destroys the DB — seed will re-apply on next run
```

### Never run
```bash
drop table        # Never issue destructive SQL outside of migrations
git push --force  # Never force-push on master
```

### Code style
- **Formatter**: `black` (line length 88)
- **Linter**: `ruff` (fixes applied automatically with `--fix`)
- **Type hints**: Required on all function signatures
- **Pydantic**: Use `model_validate()` not `.from_orm()` (Pydantic v2)

---

## Workflow: Adding a New Endpoint

Follow this order strictly:
1. Add/update the Pydantic schema in `schemas.py` (with validation constraints)
2. Write a failing test in `backend/tests/`
3. Implement the endpoint in `routers/`
4. If logic is complex, extract it to `services/`
5. Run `make test` — all tests must pass
6. Run `make format && make lint` — no violations
7. Trigger DocsAgent to update `docs/API.md`

---

## Agent Workflow Sequence

For any code change:

```
GuardAgent → RefactorAgent → DocsAgent
```

1. **GuardAgent** audits the changed file(s) against the architecture rules above and outputs a violation checklist.
2. **RefactorAgent** consumes the checklist and applies the minimum changes to fix all violations, then runs `make lint && make test`.
3. **DocsAgent** reads `http://localhost:8000/openapi.json`, diffs it against `docs/API.md`, and updates the docs to match.

See `.github/agents/` for each agent's full system prompt.
