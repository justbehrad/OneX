# OneX — AI-Powered Business Management Platform
# وان‌اکس — پلتفرم هوشمند مدیریت کسب‌وکار

OneX is a multi-tenant business management platform: a shared core (identity, tenancy, RBAC,
contacts, workflow, notifications, reporting, documents, audit, events) with pluggable business
modules (CRM, Projects, Contracts, ...) and a shared AI service layer that flows through every
module.

**Design principle: AI proposes, humans decide.** Every AI output is rejectable, traceable
(model, prompt, data refs, confidence) and permission-aware. Human-in-the-loop is mandatory at
every decision point.

## Status

Built by an orchestrator + 30 worker agents in 4 waves — see `AGENTS.md` (ownership map) and
`contracts/` (frozen data model, events, module & AI contracts). Wave log in `docs/integration/`.

## Architecture (summary)

```
React SPA (Vite, TS, Tailwind, i18n en/fa RTL)
        │  /api/v1  (JWT)
        ▼
Django API  ── auto-discovered apps: core, tenancy, identity, rbac, contacts, events,
        │                    org, workflow, notifications, reporting, documents, audit,
        │                    api_gateway, webhooks, crm, projects, contracts, search, seed, observe
        │                    ai/{core, summarization, extraction, classification, rag,
        │                            copilot, prediction, agent, evals}
        ▼
Event bus (transactional outbox → Celery) · Postgres · Redis
```

## Quickstart

```bash
# Option A — docker (recommended)
cp .env.example .env
docker compose -f infra/docker-compose.yml up --build
# frontend http://localhost:5173 · API http://localhost:8000/api/v1

# Option B — local dev
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend && python manage.py migrate --run-syncdb && python manage.py runserver
# another terminal: cd frontend && npm install && npm run dev
```

Default `AI_PROVIDER=mock` — the platform runs with **zero API keys** (deterministic offline AI).
Set `AI_PROVIDER=openai` + `OPENAI_API_KEY` for a real model.

## Repository layout

```
contracts/            frozen contracts (data model, events, module & AI contract)
backend/              Django 5 + DRF monorepo (apps auto-discovered)
frontend/             React 18 + TS + Vite (modules auto-registered)
infra/                docker-compose
docs/                 architecture, API catalog, integration wave reports
AGENTS.md             ownership map + coordination rules
```

## Documentation

- `contracts/` — start here
- `docs/architecture.md`, `docs/api.md` — full diagrams and endpoint catalog
- `docs/integration/` — per-wave integration reports
- `docs/seed-demo.md` — demo data (two tenants, full CRM/projects/contracts)
