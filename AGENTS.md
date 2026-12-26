# AGENTS.md — OneX Ownership Map & Coordination Rules

**Orchestrator**: leads the build. **Workers**: one agent per owned area, spawned in waves.
**Stack**: React 18 + TS + Vite · Django 5 + DRF · Postgres · Redis/Celery. Contracts live in `contracts/` — **read them first, obey them always**.

## Coordination rules (non-negotiable)
1. Workers may create/modify files ONLY inside their owned paths below. Everything else is read-only.
2. `contracts/`, `AGENTS.md`, `backend/config/`, root `package.json`/scaffold files are **Orchestrator-owned**. Workers never edit them.
3. Need a change to a frozen contract or to another agent's file? Write `docs/contract-change-requests/<slug>.md` — do NOT edit.
4. Shared interfaces are read-only for workers. Only the Orchestrator edits contracts.
5. Modules never implement AI logic; they consume AI endpoints. AI services never touch module ORMs; they use READERS/ACTIONS + the event bus.
6. No worker spawns sub-agents. Keep each worker ≤ ~12 files / ~900 lines. No TODO/placeholder stubs in MVP code.
7. Commit convention: `feat(<area>): <summary> [W<n>/<agent-id>]` — the Orchestrator publishes each worker's unit as its own commit(s); workers deliver files + a report.
8. Every worker report has exactly 8 sections: Files / Interfaces / Events / Permissions / Tests / Assumptions / Did NOT touch / Integration notes.

## Ownership map

### Wave 0 — Orchestrator (done first, freezes everything)
`contracts/**`, `AGENTS.md`, `README.md`, `.gitignore`, `Makefile`, `.env.example`, `infra/**`,
`backend/manage.py`, `backend/requirements.txt`, `backend/Dockerfile`, `backend/config/**`,
`backend/apps/core/**`, `backend/apps/events/**` (seed: outbox/bus/registry/tasks),
`backend/apps/{tenancy,identity,rbac,contacts}/models.py` (+apps.py seeds), `backend/apps/ai/core/**` (seed), `backend/apps/ai/prompts/**` (seed), seed migrations,
`frontend/*.{json,ts,js,html}`, `frontend/src/main.tsx`, `frontend/src/index.css`, `frontend/src/vite-env.d.ts`, `frontend/src/app/**`, minimal `frontend/src/core/**` seeds.

### Wave 1 — Platform Core (12 parallel agents)
| Agent | Owned paths (exclusive) | Deliverable |
| --- | --- | --- |
| W1/A1 | `backend/apps/identity/**` (except frozen `User` model fields) | JWT auth endpoints (token/refresh/me/password) with tenant claims, user API |
| W1/A2 | `backend/apps/tenancy/**` (except frozen `Tenant`) | tenant API, `middleware.py` (TenantContextMiddleware sets contextvar from request.user), isolation tests |
| W1/A3 | `backend/apps/rbac/**` (except frozen `Role`/`UserRole`/`services.py` core) | role API, role assignment, `create_system_roles` on tenant creation, permission catalog |
| W1/A4 | `backend/apps/org/**` | OrgUnit CRUD + tree endpoint (company/unit/team) |
| W1/A5 | `backend/apps/contacts/**` (except frozen models) | Account/Contact APIs, search, read services + `register_reader` for AI |
| W1/A6 | `backend/apps/workflow/**` | WorkflowDefinition/WorkflowRun models, linear engine with approval step, API |
| W1/A7 | `backend/apps/notifications/**` | Notification + TaskItem APIs, event consumers (notify on account.created, workflow approval) |
| W1/A8 | `backend/apps/reporting/**` | metric registry + `GET /reporting/summary/`, seed providers |
| W1/A9 | `backend/apps/documents/**`, `backend/apps/audit/**` | upload/list documents (sha256), AuditEvent service + API |
| W1/A10 | `backend/apps/api_gateway/**`, `backend/apps/webhooks/**` | `/platform/health|modules|permissions`, HMAC webhook deliveries |
| W1/A11 | `backend/apps/events/**` (hardening beyond seed) | dispatch retry policy, replay command, subscriber tests |
| W1/A12 | `frontend/src/core/**`, `frontend/src/app/**` | full design system, AppShell (sidebar/topbar/locale/RTL), Dashboard, global Search page, AIPanel polish, DataTable/Modal/Toast, i18n en+fa |

### Wave 2 — Business Modules (7 parallel agents)
| Agent | Owned paths | Deliverable |
| --- | --- | --- |
| W2/B1 | `backend/apps/crm/**` | Lead/Opportunity, convert action, events, `register_reader`, metric provider, `register_action("crm.opportunity.update_stage")`, consumes `ai.prediction.ready` |
| W2/B2 | `frontend/src/modules/crm/**` | Leads list/detail, Pipeline board, Opportunity detail + AIPanel, i18n en/fa |
| W2/B3 | `backend/apps/projects/**` | Project/Task, board endpoint, events, `register_reader`, metric provider |
| W2/B4 | `frontend/src/modules/projects/**` | Projects list/detail, task board, i18n en/fa |
| W2/B5 | `backend/apps/contracts/**`, `frontend/src/modules/contracts/**` | Proposal/Contract status flow, events, reader; proposals/contracts pages + AIPanel, i18n |
| W2/B6 | `backend/apps/{support,hr,procurement,finance,inventory}/**` | POST-MVP scaffolds only: apps.py, 1 minimal model each, urls, manifest (`status: "post-mvp"`) |
| W2/B7 | `backend/apps/search/**`, `backend/tests_integration/**` | SearchDocument index + `GET /search/?q=`, event consumers; cross-module integration + negative permission tests |

### Wave 3 — AI Service Layer (6 parallel agents)
| Agent | Owned paths | Deliverable |
| --- | --- | --- |
| W3/C1 | `backend/apps/ai/summarization/**`, `backend/apps/ai/content/**`, additive entries in `backend/apps/ai/prompts/registry.py` | Summarize + Generate endpoints per contract, prompt entries, tests |
| W3/C2 | `backend/apps/ai/extraction/**`, `backend/apps/ai/classification/**` | Extract + Classify endpoints, lead consumer (`crm.lead.classified`), tests |
| W3/C3 | `backend/apps/ai/rag/**` | Chunk model, mock+openai embedders, ingest consumers, semantic search endpoint, tests |
| W3/C4 | `backend/apps/ai/copilot/**`, `backend/apps/ai/prediction/**` | Copilot query endpoint (context via READERS), win-probability prediction + `ai.prediction.ready`, tests |
| W3/C5 | `backend/apps/ai/agent/**` | AgentRun plan/execute, AIProposal approvals endpoints, executes only registered ACTIONS, tests incl. negative |
| W3/C6 | `backend/apps/ai/core/**` (harden beyond seed), `backend/apps/ai/evals/**` | real guard hardening + denial audit, TokenBudget/cost guard, calls API, eval harness + golden set |

### Wave 4 — Cross-cutting & Hardening (5 parallel agents)
| Agent | Owned paths | Deliverable |
| --- | --- | --- |
| W4/D1 | `backend/tests_security/**`, `docs/security-review.md` | tenant-isolation matrix tests, AI data-leak tests, security findings doc |
| W4/D2 | `docs/performance.md`, `scripts/loadtest/**`, `backend/tests_perf/**` | indexing/N+1 review, locustfile, query-count tests |
| W4/D3 | `backend/apps/observe/**`, `docs/observability.md`, `scripts/ai_metrics.py` | request-log middleware (wrapped by `config/middleware.py`), AI metrics snapshot script |
| W4/D4 | `backend/apps/seed/**`, `docs/seed-demo.md`, `scripts/demo.sh` | `seed_demo` management command (2 tenants, users, full CRM/projects/contracts data), demo script |
| W4/D5 | `docs/**` (architecture/api/dev-guide), `infra/**`, `README.md` (final rewrite) | architecture diagram (ASCII), API catalog, deploy guide, compose hardening |

## MVP cut line (do not expand scope)
MVP = Platform Core + CRM + Projects/Tasks + Contracts + AI (Summarization, Extraction, Classification, RAG, Prediction-win-probability) + Co-Pilot + one human-approved agent.
Support/HR/Procurement/Finance/Inventory = post-MVP scaffolds only. Everything else needs Orchestrator approval.

## Worker report format (enforced)
1. Files (paths) · 2. Interfaces exposed · 3. Events emitted/consumed · 4. Permissions required ·
5. Tests added · 6. Assumptions/open questions · 7. What I did NOT touch (boundary proof) · 8. Integration notes.
