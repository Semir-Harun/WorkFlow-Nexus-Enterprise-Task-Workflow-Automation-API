#!/usr/bin/env bash
set -euo pipefail

# Default values
: "${HOST:=0.0.0.0}"
: "${PORT:=8000}"
: "${APP_MODULE:=app.main:app}"

# Run migrations if Alembic is available and DATABASE_URL is set
if command -v alembic >/dev/null 2>&1; then
  echo "[entrypoint] Running Alembic migrations..."
  alembic upgrade head || echo "[entrypoint] Alembic migration failed or not configured; continuing"
fi

# Start the application
exec uvicorn "$APP_MODULE" --host "$HOST" --port "$PORT"