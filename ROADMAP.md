# WorkFlow Nexus Roadmap

This roadmap provides a lightweight backlog and release trajectory. Mirror items to a GitHub Projects board (columns: Backlog → Next → In Progress → Done) for visibility.

## Version Milestones

- v1.1.0 (Minor): Metrics refinements, automation rule simulation, frontend starter scaffold.
- v1.2.0 (Minor): OpenTelemetry traces, advanced Prometheus gauges/counters, task queue depth monitoring.
- v1.x Patch Series: Bug fixes, doc tweaks, dependency upgrades, minor performance improvements.
- v2.0.0 (Major): Breaking schema changes (multi-tenancy/orgs), refresh token rotation logic overhaul, RBAC roles expansion.

## Column: Backlog

| Item | Description | Notes |
|------|-------------|-------|
| Rule Simulation Endpoint | Dry-run automation rule evaluation returning intended actions | Avoid side-effects for testing rules |
| Scheduled Rules (Celery Beat) | Allow cron-like triggers independent of events | Extend rule model with schedule field |
| Frontend Dashboard (React/Vite) | Minimal UI for projects, tasks, rules | Public demo value |
| OpenTelemetry Integration | Trace FastAPI requests and Celery tasks | Adds distributed observability |
| Task Queue Depth Metric | Gauge Celery queue length periodically | Prometheus collector thread |
| Rule Trigger Metric Labels | Counter by event type (limit cardinality) | Use controlled enum labels |
| pip-audit CI Step | Security vulnerability scanning | Break build on high severity |
| Refresh Token Rotation | Implement rotating refresh tokens table | Security hardening |
| RBAC Expansion | Roles: admin, manager, member with granular route guards | Requires role field & dependency changes |
| Multi-tenancy (v2) | Organization entity + scoped queries | Potential breaking change |
| API Rate Limit Tiering | Different limits for auth vs general CRUD | Extends limiter configuration |
| Slack Threading Support | Post replies in existing thread IDs | Optional thread_id field |
| Email Templating | Jinja2 templates for transactional emails | Reduces duplication |
| Notification Preferences | User-level opt-in/out settings | Model + filter in automation engine |

## Column: Next (Shortlist)

| Item | Rationale |
|------|-----------|
| Rule Simulation Endpoint | Enhances trust in rule logic pre-deployment |
| Frontend Dashboard (React/Vite) | Showpiece for recruiters; increases engagement |
| pip-audit CI Step | Immediate security credibility boost |
| Scheduled Rules | Broadens automation capabilities |

## Column: In Progress

(Keep empty until work begins; move items here when branches are opened.)

## Column: Done

| Version | Highlights |
|---------|-----------|
| v1.0.0 | Auth, CRUD, Automation rules, Celery, Slack/Email actions, Structured logging, Rate limiting, Health, Metrics, Versioned OpenAPI, Docker release workflow |
| v1.0.x | Patch improvements (to be filled as released) |

## Board Mirroring Instructions

1. Create GitHub Project (Beta) → Table view.
2. Columns: Backlog, Next, In Progress, Done.
3. Convert each row above to issues (link ROADMAP for context).
4. Use labels (feat, obs, sec, perf, ui, breaking) to categorize.
5. Automate moving to Done via a workflow triggered on issue closed.

## Prioritization Guidelines

- Security & correctness > observability > performance > UX polish.
- Avoid simultaneous large changes (e.g., multi-tenancy + RBAC overhaul); stage them.
- Keep patch releases focused and narrow.

## Risk & Mitigation Notes

| Risk | Mitigation |
|------|------------|
| Metrics Cardinality Explosion | Limit label combinations (use enum values only) |
| Automation Rule Side-effects | Add simulation/dry-run before widen usage |
| Secret Leakage in Logs | Always redact tokens in logging filters |
| Celery Worker Drift | Add version tag environment variable, expose in /healthz |
| Bcrypt Performance | Tune rounds based on environment, test startup times |

## Stretch Ideas

- Multi-cloud deployment GitHub Action matrix (AWS/GCP/Azure) with cost summary.
- Live rule editing with WebSocket preview.
- AI-assisted rule recommendation based on historical patterns.

## Exit Criteria for v2.0.0

- Org model implemented; all queries filtered by org_id.
- Migration guide (MIGRATION.md) documents required cutover steps.
- Load test baseline produced (tasks & rule triggers).

---
Iterate deliberately; keep releases frequent and low-risk to signal ongoing maintenance.
