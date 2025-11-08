# How I Built a Production-Ready FastAPI Backend with Background Automations and CI/CD

Building a realistic, portfolio-ready backend means more than CRUD. This guide walks through WorkFlow Nexus — a FastAPI service with authentication, projects/tasks, an automation engine (Celery + Redis), observability (logging, health, metrics), and a clean release/deployment story.

Live Demo (optional): https://your-app.onrender.com (Swagger at /docs)
Repo: https://github.com/your-user/workflow-nexus

---

## Why this stack?

- FastAPI: modern, type-friendly, excellent dev UX and OpenAPI support
- SQLAlchemy + Alembic: solid ORM with explicit migrations
- Celery + Redis: production-proven async workers for background automations
- Pytest: reliable testing experience; in-memory SQLite for fast suite runs
- Docker + GitHub Actions: reproducible builds, CI/CD, and release tagging

## Domain modelling

Core entities:
- User(id, email, password_hash, role)
- Project(id, name, description, owner_id)
- Task(id, title, status, assigned_to, project_id)
- AutomationRule(id, name, trigger_event, action_type, target)

ER diagram: see `docs/schema.puml`

## Authentication & security

JWT-based access tokens with a configurable password hashing scheme (pbkdf2_sha256 for dev/test; bcrypt for prod). Optional per-route rate limiting and security headers.

Register route:
```python
# app/routes/auth.py
@router.post("/register", response_model=UserOut)
@register_decorator
def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = register_user(db, payload.email, payload.password)
    return user
```

Token route:
```python
@router.post("/token", response_model=Token)
@token_decorator
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    tokens = create_tokens_for_user(user)
    return {"access_token": tokens["access_token"], "token_type": "bearer"}
```

## Automation engine

Rules define a trigger event and an action. On `task.created`, the API publishes work to Celery for Slack or Email notifications.

Trigger emit:
```python
# app/routes/tasks.py
automation_service.trigger_event(db, TriggerEvent.TASK_CREATED, task.id, project_id=task.project_id)
```

Worker task (snippet):
```python
# app/worker.py (simplified)
@app.task
def send_email_notification(to: str, subject: str, html_body: str):
    email_sender.send_html_email(to=to, subject=subject, html=html_body)
```

## Observability (logging, health, metrics)

- Structured JSON logging via Loguru (toggleable)
- `/healthz` endpoint with DB liveness check
- `/metrics` (Prometheus): counters for users/projects/tasks, and a latency histogram

Metrics setup:
```python
# app/main.py (excerpt)
if settings.ENABLE_METRICS:
    from app.core.metrics import metrics_response, REQUEST_LATENCY_SECONDS
    @app.middleware("http")
    async def metrics_latency(request: Request, call_next):
        start = time(); response = await call_next(request)
        REQUEST_LATENCY_SECONDS.labels(request.method, request.url.path).observe(time()-start)
        return response

    @app.get("/metrics")
    def metrics_endpoint():
        return metrics_response()
```

## Testing strategy

- In-memory SQLite with StaticPool for fast, reliable tests
- Dependency override for `get_db` in tests
- Coverage badge regenerated via PowerShell helper

Fixture setup:
```python
# app/tests/conftest.py
engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal();
    try: yield db
    finally: db.close()
```

Example test:
```python
# app/tests/test_auth.py
def test_register_and_login(client):
    r = client.post("/auth/register", json={"email":"test@example.com","password":"secret"})
    assert r.status_code == 200
    t = client.post("/auth/token", data={"username":"test@example.com","password":"secret"})
    assert t.status_code == 200
    assert "access_token" in t.json()
```

## Docker & CI/CD

Dockerfile: multi-stage build with a non-root user; entrypoint runs Alembic migrations before starting Uvicorn.

GitHub Actions:
- Test workflow on PRs and pushes
- Docker release workflow builds/pushes to GHCR on tag push (vX.Y.Z + latest)

Release steps:
```powershell
git tag v1.0.1
git push --tags
```

## Docs & OpenAPI

- Auto-generated OpenAPI at `/docs` and `/openapi.json`
- Scripted exports to versioned files under `docs/openapi/vX.Y.Z.json`
- Coverage badge and ER diagram automation

## Frontend showpiece (optional)

Create a minimal React + Vite dashboard:
```
frontend/
  src/
    api/Client.ts        # axios with token injection
    auth/AuthContext.tsx # manages access token
    pages/Dashboard.tsx
    components/ProjectList.tsx
    components/TaskList.tsx
```

`Client.ts` example:
```ts
import axios from 'axios';
const client = axios.create({ baseURL: import.meta.env.VITE_API_URL });
client.interceptors.request.use(cfg => {
  const token = localStorage.getItem('access');
  if (token) cfg.headers.Authorization = `Bearer ${token}`;
  return cfg;
});
export const listProjects = async () => (await client.get('/projects/')).data.items;
```

Deploy the frontend to Netlify/Vercel; set `VITE_API_URL` to your backend URL.

## Lessons learned

- Make hashing algorithms configurable to avoid platform-specific build issues (bcrypt)
- Avoid creating tables at import time; let tests/migrations control lifecycle
- Be cautious with rate limiting and metrics labels to prevent cardinality explosions
- Favor small, frequent releases with clear CHANGELOG entries

## What to build next

- Rule simulation endpoint, scheduled rules, OpenTelemetry traces
- Frontend polish: rule editor + live preview
- Security & compliance: pip-audit in CI, secrets scanning, stricter CSP

## Visuals

- Architecture diagram: see README (Mermaid)
- ER diagram: `docs/schema.puml`
- Swagger screenshot: `docs/swagger.png`

---
If this was helpful, ⭐ the repo and reach out if you want to see the frontend showpiece or deeper metrics/tracing!
