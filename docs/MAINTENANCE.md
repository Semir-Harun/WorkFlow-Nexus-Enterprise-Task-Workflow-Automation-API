# Maintenance & Iteration Guide

This document outlines lightweight, repeatable habits to keep WorkFlow Nexus fresh, credible, and evolving without heavy ongoing effort.

## 1. Versioning & Tagging

Semantic Versioning (MAJOR.MINOR.PATCH):
- PATCH: Bug fix / doc tweak / tiny refactor (no schema change) → v1.0.1, v1.0.2
- MINOR: Backwards‑compatible feature(s) (e.g., metrics endpoint, new automation action) → v1.1.0
- MAJOR: Breaking schema / auth / deployment changes → v2.0.0

Tag flow (always run tests first):
```powershell
pytest -q
./scripts/dev.ps1 openapi
# update CHANGELOG.md (prepend new section)
git add CHANGELOG.md docs/openapi.json docs/openapi/v1.1.0.json
git commit -m "chore: release v1.1.0"
git tag v1.1.0
git push origin main --tags
```

## 2. CHANGELOG Hygiene
- Keep an Unreleased section at top during development.
- On release: convert Unreleased → new version dated line, add new empty Unreleased section stub.
- Headings: Added / Changed / Fixed / Removed / Security.

Optional automation: use `git cliff` or `github-changelog-generator` in CI to build drafts.

## 3. OpenAPI Archiving Strategy
- Current spec: `docs/openapi.json`.
- Versioned specs: `docs/openapi/vX.Y.Z.json`.
- At first MINOR bump beyond a MAJOR (e.g., leaving 1.0.x → 1.1.0), archive an entire folder copy:
  - Move `docs/openapi/v1.0.*.json` into `docs/versions/v1.0/` (create if missing).
  - Keep only the latest patch inside `docs/openapi/` plus the new version export.

Manual archive helper (PowerShell):
```powershell
$newMinor = "1.1.0"
./scripts/dev.ps1 openapi
Copy-Item docs/openapi.json "docs/openapi/v$($newMinor).json"
if (!(Test-Path docs/versions/v1.0)) { New-Item -ItemType Directory docs/versions/v1.0 | Out-Null }
Get-ChildItem docs/openapi/v1.0.*.json | Move-Item -Destination docs/versions/v1.0/
```

## 4. Coverage Badge Refresh
Run after meaningful test changes:
```powershell
./scripts/dev.ps1 coverage
```
Commit the updated `docs/coverage-badge.svg`. Keep coverage >90% as a quality signal.

Optional CI step: Add nightly workflow to regenerate and push badge on main if changed.

## 5. Dependency Maintenance
Dependabot already configured (weekly). When merging updates:
- Run full test suite + coverage.
- If security patches: bump patch version and release.

Add `pip-audit` job (future enhancement) to flag CVEs:
```yaml
- name: Security audit
  run: pip install pip-audit && pip-audit
```

## 6. Metrics & Observability Evolution
Current: Basic counters + latency histogram at `/metrics`.
Future enhancements:
- Add task queue depth gauge (Celery inspect).
- Add rule trigger counter per event type (label caution: limit cardinality).
- Integrate Prometheus Pushgateway for worker-specific metrics if needed.
- Add OpenTelemetry traces (FastAPI middleware + OTLP exporter) for distributed tracing.

## 7. Frontend Showpiece Roadmap (Optional)
Goal: Lightweight dashboard (React + Vite) to visualize projects, tasks, automation rules.

Suggested structure:
```
frontend/
  src/
    api/Client.ts        # axios wrapper with auth token injection
    auth/AuthContext.tsx # handle login & token refresh
    components/
      ProjectList.tsx
      TaskList.tsx
      RuleList.tsx
    pages/
      Login.tsx
      Dashboard.tsx
      ProjectDetail.tsx
    hooks/
      useProjects.ts
      useTasks.ts
    utils/token.ts
  vite.config.ts
  package.json
```

Auth Flow:
1. User submits credentials to `POST /auth/token`.
2. Store access token in memory (context); optional refresh pattern later.
3. Attach token via axios interceptor `Authorization: Bearer <token>`.
4. Guard private routes with context check.

API Client example (axios):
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

Deployment: Netlify / Vercel static build; set `VITE_API_URL` to backend URL.

## 8. Future Automation Enhancements
- Rule Editor UI (create/test rules live).
- Simulation endpoint: dry-run automation rule evaluation without firing actions.
- Scheduled rules (cron-like) via Celery Beat.
- Dead letter / retry dashboard (Celery events stream).

## 9. Article Outline (Public Write-Up)
Title: "How I Built a Production-Ready FastAPI Backend with Background Automations and CI/CD"
Sections:
1. Intro & Goals (portfolio + realistic patterns)
2. Tech Stack Rationale (FastAPI, Celery, Redis, Postgres, Alembic)
3. Domain Modeling (Users, Projects, Tasks, AutomationRules)
4. Authentication & Security (JWT, hashing strategy, rate limiting)
5. Automation Engine (event triggers, Celery tasks, retries)
6. Observability (structured logs, health, metrics, coverage)
7. CI/CD & Release Management (tests, Docker, tags, OpenAPI versioning)
8. Performance & Scaling Considerations (connection pooling, async potentials, caching ideas)
9. Lessons Learned (pitfalls: bcrypt portability, test DB, patching order)
10. Roadmap (frontend, tracing, advanced metrics)
11. Call to Action (GitHub repo link, contact)

Include diagrams (architecture mermaid, ER), metric snippet, and sample test.

## 10. Lightweight Roadmap Template
Maintain a `ROADMAP.md` or GitHub Projects board with columns: Backlog / Next / In Progress / Done; review monthly.

## 11. Quick Checklist for a Patch Release
- [ ] Tests green
- [ ] Coverage badge updated (if changed)
- [ ] CHANGELOG updated
- [ ] OpenAPI exported & versioned spec copied
- [ ] Tag pushed & Docker image built
- [ ] Optional: README tweaks / screenshot refresh

## 12. Archival & Sunset Policy
When reaching v2.0.0:
- Move all `v1.*` specs under `docs/versions/v1.x/`
- Keep final v1 CHANGELOG section intact; start fresh MAJOR header
- Add MIGRATION.md for breaking changes

---
Adopt small, consistent habits; avoid large unplanned rewrites. This keeps the repository credible and active for recruiters and collaborators.
