Param(
    [Parameter(Position=0,Mandatory=$true)]
    [string]$Command
)

# Simple developer convenience script
# Usage: ./scripts/dev.ps1 run | worker | test | migrate | openapi | coverage | schema

$ErrorActionPreference = 'Stop'

function Require-Venv {
    if (-not (Test-Path .\.venv\Scripts\Activate.ps1)) {
        Write-Error 'Virtual environment not found. Create with: python -m venv .venv'
    }
    . .\.venv\Scripts\Activate.ps1
    $env:PYTHONPATH='.'
}

switch ($Command) {
    'run' {
        Require-Venv
        uvicorn app.main:app --reload
    }
    'worker' {
        Require-Venv
        celery -A app.worker.celery_app worker --loglevel=info
    }
    'test' {
        Require-Venv
        pytest -q -s
    }
    'migrate' {
        Require-Venv
        if (-not $env:DATABASE_URL) { Write-Host 'DATABASE_URL not set; using default from .env'; }
        alembic upgrade head
    }
    'openapi' {
        Require-Venv
        python scripts\export_openapi.py
    }
    'coverage' {
        Require-Venv
        pytest --cov=app --cov-report=term --cov-report=xml
        python scripts\gen_coverage_badge.py
    }
    'schema' {
        Require-Venv
        python scripts\gen_er_diagram.py
    }
    Default {
        Write-Host "Unknown command '$Command'"
        Write-Host 'Commands: run | worker | test | migrate | openapi | coverage | schema'
        exit 1
    }
}
