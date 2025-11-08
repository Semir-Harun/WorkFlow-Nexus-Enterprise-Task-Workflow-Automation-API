# Simple cross-platform Makefile (works on macOS/Linux; on Windows use scripts/dev.ps1)

.PHONY: run worker test migrate openapi coverage schema

run:
	uvicorn app.main:app --reload

worker:
	celery -A app.worker.celery_app worker --loglevel=info

# Requires a configured venv or system python with deps
# Set PYTHONPATH so app/ is importable
export PYTHONPATH=.

test:
	pytest -q

coverage:
	pytest --cov=app --cov-report=xml && python scripts/gen_coverage_badge.py

openapi:
	python scripts/export_openapi.py

schema:
	python scripts/gen_er_diagram.py
