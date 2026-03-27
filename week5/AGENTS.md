# AGENTS.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Overview

Minimal full-stack notes/action-items app: FastAPI + SQLite (SQLAlchemy) backend, vanilla JS/HTML/CSS frontend (no Node toolchain), pytest tests, black + ruff linting.

## Setup

Dependencies are defined in `pyproject.toml` at the **monorepo root** (`modern-software-dev-assignments/`), not inside `week5/`. Install from the repo root:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Optionally install pre-commit hooks (config is at `week5/pre-commit-config.yaml`):

```bash
pre-commit install -c week5/pre-commit-config.yaml
```

## Commands

All `make` targets must be run from the `week5/` directory. The Makefile sets `PYTHONPATH=.` automatically.

| Command | Action |
|---|---|
| `make run` | Start the dev server at `http://localhost:8000` (`HOST`/`PORT` env vars override defaults) |
| `make test` | Run all tests with pytest |
| `make format` | Auto-format with black then ruff --fix |
| `make lint` | Lint with ruff (no auto-fix) |
| `make seed` | Manually apply `data/seed.sql` to the database |

Run a single test file:

```bash
PYTHONPATH=. pytest -q backend/tests/test_notes.py
```

Run a single test by name:

```bash
PYTHONPATH=. pytest -q -k "test_create_and_list_notes"
```

API docs are available at `http://localhost:8000/docs` when the server is running.

## Architecture

### Request flow

```
HTTP request
  → FastAPI (backend/app/main.py)
    → Router (backend/app/routers/)
      → SQLAlchemy Session via get_db() dependency (backend/app/db.py)
        → Model (backend/app/models.py)
      → Pydantic schema for response (backend/app/schemas.py)
```

### Backend (`backend/app/`)

- **`main.py`**: App entrypoint. Startup event creates all tables (`Base.metadata.create_all`) and calls `apply_seed_if_needed()`. Mounts the frontend directory at `/static` and serves `frontend/index.html` at `/`. Registers two routers.
- **`db.py`**: Creates the SQLAlchemy engine pointing at `./data/app.db` (overridable via `DATABASE_PATH` env var, loaded from `.env`). Provides two session helpers:
  - `get_db()` — generator for FastAPI `Depends()` injection; auto-commits on success, auto-rollbacks on exception.
  - `get_session()` — context manager for use outside FastAPI request context.
  - `apply_seed_if_needed()` — seeds `data/seed.sql` only when the DB file is newly created.
- **`models.py`**: Two SQLAlchemy models — `Note` (id, title, content) and `ActionItem` (id, description, completed).
- **`schemas.py`**: Pydantic v2 schemas. `*Read` schemas use `from_attributes = True` for ORM compatibility. `model_validate()` is used (not the deprecated `.from_orm()`).
- **`routers/notes.py`**: `GET/POST /notes/`, `GET /notes/search/?q=`, `GET /notes/{id}`.
- **`routers/action_items.py`**: `GET/POST /action-items/`, `PUT /action-items/{id}/complete`.
- **`services/extract.py`**: Pure function `extract_action_items(text)` — extracts lines ending with `!` or starting with `TODO:` from freeform text.

### Frontend (`frontend/`)

Static HTML/CSS/JS served directly by FastAPI — no build step. `app.js` calls the API endpoints via `fetch` and manipulates the DOM directly.

### Database

SQLite file at `data/app.db` (relative to the `week5/` working directory). Schema is managed by SQLAlchemy at startup — `data/seed.sql` is only applied on first run (when the DB file does not yet exist).

### Tests (`backend/tests/`)

`conftest.py` provides a `client` fixture that creates a fresh temporary SQLite DB per test and overrides the `get_db` dependency via `app.dependency_overrides`. Tests use `fastapi.testclient.TestClient`. The `services/` layer can be tested independently without the HTTP client (see `test_extract.py`).

## Code Style

- Line length: **100** (black + ruff).
- Ruff rules enabled: `E`, `F`, `I` (isort), `UP` (pyupgrade), `B` (bugbear). `E501` and `B008` are ignored.
- Python ≥ 3.10 required.

## Planned Tasks

`docs/TASKS.md` lists the intended extension tasks for this project, including: React/Vite migration, notes search with pagination, full CRUD, tag many-to-many relations, improved extraction logic, error response envelopes, and Vercel deployment.
