from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import Settings
from app.core.logging import logger
from time import time

settings = Settings()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise Task & Workflow Automation API",
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Optional rate limiting (enabled via ENABLE_RATE_LIMITING=true)
if settings.ENABLE_RATE_LIMITING:
    try:
        from slowapi import Limiter
        from slowapi.util import get_remote_address
        from slowapi.errors import RateLimitExceeded
        from slowapi.middleware import SlowAPIMiddleware
        from fastapi.responses import JSONResponse

        limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])
        app.state.limiter = limiter
    
        @app.exception_handler(RateLimitExceeded)
        async def ratelimit_handler(request, exc):
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})

        app.add_middleware(SlowAPIMiddleware)
        logger.info(f"Rate limiting enabled with default limit: {settings.RATE_LIMIT}")
    except Exception as e:
        logger.warning(f"Rate limiting requested but not enabled: {e}")

# Optional security headers
if settings.ENABLE_SECURITY_HEADERS:
    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        # Standard headers; CSP kept permissive enough to not break Swagger UI
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        # Minimal CSP for demo; adjust for stricter production policies
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'"
        )
        # HSTS (only meaningful behind HTTPS)
        response.headers.setdefault("Strict-Transport-Security", "max-age=63072000; includeSubDomains; preload")
        return response
    logger.info("Security headers middleware enabled")

@app.get("/")
async def root():
    return {"message": "Welcome to WorkFlow Nexus API"}

from app.routes import auth as auth_router
from app.routes import projects as projects_router
from app.routes import tasks as tasks_router
from app.routes import automation as automation_router


from app.core.database import Base, engine

# NOTE: Creating tables at import time can cause issues in test environments
# where a different database is used. Table creation is handled in tests or
# via migrations (alembic) in production. Uncomment the following line for
# local development only if you want the app to create tables on startup.
# Base.metadata.create_all(bind=engine)

app.include_router(auth_router.router)
app.include_router(projects_router.router)
app.include_router(tasks_router.router)
app.include_router(automation_router.router)


@app.get("/healthz")
def healthz():
    """Basic health endpoint with optional DB check and version info."""
    db_ok = True
    try:
        from sqlalchemy import text as _text  # local import to avoid global changes
        with engine.connect() as conn:
            conn.execute(_text("SELECT 1"))
    except Exception:
        db_ok = False
    return {"status": "ok", "db": db_ok, "version": settings.APP_VERSION}

# Metrics endpoint & instrumentation (optional)
if settings.ENABLE_METRICS:
    try:
        from fastapi import Request
        from app.core.metrics import (
            USER_REGISTERED_TOTAL,
            PROJECT_CREATED_TOTAL,
            TASK_CREATED_TOTAL,
            REQUEST_LATENCY_SECONDS,
            metrics_response,
        )
        from fastapi import APIRouter

        metrics_router = APIRouter()

        @metrics_router.get("/metrics")
        def metrics_endpoint():  # pragma: no cover - simple pass-through
            return metrics_response()

        app.include_router(metrics_router)

        @app.middleware("http")
        async def metrics_latency(request: Request, call_next):  # pragma: no cover - latency measure
            if request.url.path.startswith("/metrics"):
                return await call_next(request)
            start = time()
            response = await call_next(request)
            duration = time() - start
            # Use raw path to avoid excessive cardinality from params
            try:
                REQUEST_LATENCY_SECONDS.labels(request.method, request.url.path).observe(duration)
            except Exception:
                pass
            return response

        logger.info("Metrics enabled: /metrics endpoint exposed")
    except Exception as e:  # pragma: no cover - defensive
        logger.warning(f"Metrics requested but not enabled: {e}")