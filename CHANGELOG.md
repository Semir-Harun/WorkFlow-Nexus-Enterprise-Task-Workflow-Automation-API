# Changelog

All notable changes to this project will be documented in this file.

## [v1.0.0] - 2025-11-07
### Added
- Initial production-ready release.
- FastAPI application with JWT auth, projects, tasks, automation rules.
- Celery worker with Slack & HTML email notifications (retry/backoff).
- Structured JSON logging (Loguru) + optional rate limiting & security headers.
- Pagination metadata and filtering across list endpoints.
- Alembic migrations and migration-running Docker entrypoint.
- Versioned OpenAPI export (`docs/openapi/v1.0.0.json`).
- Coverage badge generation and ER diagram PlantUML export.
- Render deployment blueprint and Docker release workflow (GHCR on tag).
- Health endpoint (`/healthz`).
- Per-route rate limiting for auth endpoints when rate limiting is enabled.

### Notes
- Default hashing scheme is pbkdf2_sha256 (set bcrypt in production).
- Rate limiting and security headers disabled by default; enable via environment flags.
- Future enhancements may include: per-route metrics, CHANGELOG automation, and more granular role policies.

---
Format inspired by Keep a Changelog. Semantic versioning intended going forward.
