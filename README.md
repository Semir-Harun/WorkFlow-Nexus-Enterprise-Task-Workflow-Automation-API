# WorkFlow Nexus – Enterprise Task & Workflow Automation API

![CI](https://img.shields.io/github/actions/workflow/status/Semir-Harun/WorkFlow-Nexus-Enterprise-Task-Workflow-Automation-API/ci.yml?branch=main)
![Coverage](docs/coverage-badge.svg)
![Python](https://img.shields.io/badge/python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688)

FastAPI-based backend for projects, tasks, users, and automation rules with Celery workers and Redis. Ships with Docker, pytest, and CI.

## Portfolio summary

WorkFlow Nexus – Enterprise Task & Workflow Automation API

A production-grade backend platform built with FastAPI, PostgreSQL, Redis, and Celery. It powers team task management, background automations (Slack & Email), and robust developer tooling — demonstrating scalable, enterprise-style backend architecture.

Highlights:

- RESTful CRUD APIs with JWT Auth & role-based access
- Real-time automation engine (Celery + Redis)
- HTML Email + Slack integrations with retry/backoff
- Structured JSON logging and optional rate limiting
- CI/CD, Alembic migrations, ~91% test coverage, and OpenAPI docs
- Dockerized multi-stage build + Render deployment blueprint
- Cross-platform developer tools (dev.ps1, Makefile)

Tech Stack: FastAPI · SQLAlchemy · PostgreSQL · Redis · Celery · Alembic · Pytest · Docker · GitHub Actions

Live Deployment: https://your-app.onrender.com (Swagger at /docs)

Docs quick links: docs/API.md · Coverage badge: docs/coverage-badge.svg

## 🌟 Project Highlights

- Real background tasks (Celery + Redis)
- Slack + Email automations with retries
- Full test suite with ~91% coverage (badged)
- CI/CD + Alembic migrations in GitHub Actions
- Dev tooling (PowerShell + OpenAPI export + ER diagram)

## Features

- Auth: JWT-based login, register, current user
- Core: Users, Projects, Tasks with audit fields
- Automation: Rules triggered on events (e.g., task.created) enqueue background jobs (Celery + Redis)
- Filtering & Pagination: Query tasks/projects with filters and `skip/limit`
- Tests: Pytest with in-memory SQLite and dependency overrides
- CI: GitHub Actions workflow for test runs

## Features

- Production DB Migrations (Alembic) – applied in CI
- Secure Auth – JWT access/refresh pattern with configurable hashing
- Background Workers – Celery + Redis for async email/slack automation
- Configurable Integrations – Toggleable SMTP and Slack via env flags
- Robust Testing – In-memory DB, automation task monkeypatching
- Pagination & Filtering – Metadata wrappers on list endpoints
- OpenAPI Export – JSON + Markdown docs
- Pydantic v2 Ready – `ConfigDict(from_attributes=True)`
- Developer Ergonomics – PowerShell dev script for run/test/migrate/openapi

## Quickstart (local)

```powershell
# From repo root
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = '.'
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for Swagger UI.

## Run with Docker

```powershell
# Build and run API, Postgres, Redis, and Celery worker
docker compose up --build
```

The API will be available on http://localhost:8000.
If you only want to run the API (without Celery/Redis), you can simply build the image and run the `api` service.

Container entrypoint automatically runs Alembic migrations before starting Uvicorn (see `scripts/entrypoint.sh`). Override host/port/module with `HOST`, `PORT`, or `APP_MODULE` env vars.

## Deploy to Render (optional)

You can deploy this repository on Render using the included `render.yaml` blueprint:

1) Push this repo to GitHub. In Render, click “New +” → “Blueprint”.
2) Point to your repo and confirm; Render will detect `render.yaml`.
3) Create two environment-level variables (or use managed services and paste their URLs):
	- `WORKFLOW_DB_URL` → `postgresql+psycopg2://<user>:<pass>@<host>:5432/<db>`
	- `WORKFLOW_REDIS_URL` → `redis://<host>:6379/0`
4) The web service uses Docker and `scripts/entrypoint.sh` to run Alembic migrations on boot.
5) Optional: set `ENABLE_EMAIL=true` and SMTP_* or `ENABLE_SLACK=true` and `SLACK_DEFAULT_WEBHOOK` to enable outbound notifications.

The blueprint also provisions a Celery worker (Docker) using the same image. Logs are structured JSON by default (`LOG_JSON=true`).

## Environment variables

Create a `.env` file (or copy `.env.example`) in the repository root:

```
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/workflow
REDIS_URL=redis://redis:6379/0
SECRET_KEY=replace-with-a-long-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_HASH_SCHEME=pbkdf2_sha256

# Email (optional)
ENABLE_EMAIL=false
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=
SMTP_TO_DEFAULT=

# Slack (optional)
ENABLE_SLACK=false
SLACK_DEFAULT_WEBHOOK=

# Logging
LOG_LEVEL=INFO
LOG_JSON=true
ENABLE_FILE_LOG=true

# Rate limiting
ENABLE_RATE_LIMITING=false
RATE_LIMIT=100/minute
```

- For production, set `PASSWORD_HASH_SCHEME=bcrypt` to use bcrypt hashing.
- Set `ENABLE_EMAIL=true` with SMTP_* values to activate real email sending.
- Set `ENABLE_SLACK=true` plus `SLACK_DEFAULT_WEBHOOK` for Slack notifications.
- Enable rate limiting with `ENABLE_RATE_LIMITING=true` and adjust `RATE_LIMIT` (e.g. `200/minute`).
- Disable structured JSON logs locally by setting `LOG_JSON=false` if preferred.

## Testing

```powershell
. .\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = '.'
pytest -q -s
```

Tests run against an in-memory SQLite database with a pooled connection. The production Docker stack uses Postgres.

### Developer helper script

Convenience PowerShell script for common tasks:

```powershell
./scripts/dev.ps1 run      # start API (reload)
./scripts/dev.ps1 worker   # start Celery worker
./scripts/dev.ps1 test     # run pytest suite
./scripts/dev.ps1 migrate  # apply Alembic migrations
./scripts/dev.ps1 openapi  # export OpenAPI docs to ./docs
./scripts/dev.ps1 coverage # run coverage and regenerate docs/coverage-badge.svg
./scripts/dev.ps1 schema   # generate ER diagram to ./docs/schema.png
```

### Export OpenAPI docs

Generates `docs/openapi.json` and a minimal `docs/API.md`:

```powershell
./scripts/dev.ps1 openapi
```

## API overview

- `POST /auth/register` – create user
- `POST /auth/token` – obtain JWT access token
- `GET /auth/me` – current user profile
- `POST /projects/` – create project (auth required)
- `GET /projects/` – list with `skip`, `limit`, and `search`
- `POST /tasks/` – create task (auth required)
- `GET /tasks/` – list with `status`, `assigned_to`, `project_id`, `skip`, `limit`
- `POST /automation/rules` – create automation rule (manager only)
- `GET /automation/rules` – list automation rules

### Example: Automation Rule

Create a rule that posts to Slack when a task is created:

```json
{
	"name": "Slack on new task",
	"trigger_event": "task.created",
	"action_type": "slack",
	"target": "https://hooks.slack.com/services/T000/B000/XXXX"
}
```

## Notes

- Hashing: By default we use `pbkdf2_sha256`; switch to `bcrypt` in production via `PASSWORD_HASH_SCHEME`.
- Migrations: Alembic migrations included and applied in CI.
- Logging: `loguru` configured for console/file outputs.
- Automation: Email and Slack rule actions enqueue Celery tasks (`send_email_notification`, `post_slack_notification`).
- Pagination: List endpoints return metadata wrapper (`total`, `skip`, `limit`, `items`).

## Visuals

- ER Diagram: generated as PlantUML to `docs/schema.puml`
	- Command: `./scripts/dev.ps1 schema`
	- Render with a PlantUML viewer or VS Code extension to PNG/SVG
- Swagger UI: open http://localhost:8000/docs (screenshot recommended for README)
  
	Example screenshot:
  
	![Swagger UI](docs/swagger.png)

## Architecture (Mermaid)

```mermaid
flowchart LR
	subgraph Client
		A[User]
	end
	A --> B[FastAPI App]
	B -->|JWT Auth| U[(Users Table)]
	B -->|CRUD Projects/Tasks| P[(Projects Table)]
	B -->|CRUD Tasks| T[(Tasks Table)]
	B -->|Rules| R[(AutomationRules Table)]
	B -->|Publish Events| Q[(Redis Broker)]
	Q --> C[Celery Worker]
	C -->|Send Email/Slack| S[(External Services)]
	B -->|OpenAPI Export| O[(docs/openapi/*.json)]
	B -->|Structured Logs| L[(Console/File)]
```

## Versioned OpenAPI

Each release tag writes a frozen spec under `docs/openapi/vX.Y.Z.json` alongside the current `docs/openapi.json`.

### Maintenance & Iteration

- Small changes (bug fixes, docs): bump patch and tag, e.g.:

```powershell
git tag v1.0.1
git push --tags
```

- After major updates, re-generate coverage badge:

```powershell
./scripts/dev.ps1 coverage
```

- When you pass ~v1.1, archive the v1.0 specs under `docs/versions/` (see `docs/MAINTENANCE.md`).

See `docs/MAINTENANCE.md` for a practical checklist (versioning, OpenAPI archiving, coverage refresh, frontend plan) and `ROADMAP.md` for backlog priorities. A full write-up lives at `docs/ARTICLE.md`.

## Release workflow (Docker)

Pushing a tag like `v1.0.1` triggers GitHub Actions (`docker-release.yml`) to build and push images to GHCR:

Images:
- `ghcr.io/<owner>/workflow-nexus:v1.0.1`
- `ghcr.io/<owner>/workflow-nexus:latest`

Tag and push a release (example v1.0.0):

```powershell
git tag v1.0.0
git push origin v1.0.0
```

## Security & Ops Notes

- Optional security headers via `ENABLE_SECURITY_HEADERS=true`.
- Optional rate limiting (`ENABLE_RATE_LIMITING=true`, `RATE_LIMIT=100/minute`).
- Migrations auto-run on container start (`entrypoint.sh`).

## Next steps

- Add pagination metadata (total count) to list endpoints
- Add Alembic migrations and CI migration checks
- Wire real email/Slack providers for automation actions
- Harden security (rate limiting, CORS policies, secrets handling)

## License

MIT
