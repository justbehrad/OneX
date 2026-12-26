# OneX — Tech Stack (FROZEN at Wave 0)

> Frozen by the Orchestrator. Workers MUST NOT change these decisions.
> If a change is needed, write `docs/contract-change-requests/<slug>.md` and stop.

## Backend
- Python 3.12 · Django >=5.0,<5.2 · DRF >=3.15 · djangorestframework-simplejwt · django-cors-headers · python-dotenv · httpx · celery[redis] · redis · psycopg[binary]
- SQLite fallback when `POSTGRES_HOST` is unset (local dev/tests); Postgres 16 in docker-compose.
- Layout: `backend/` project root. Settings: `config/settings/base.py` (env-driven, single module).
- Django apps: `backend/apps/<name>/` (python path `apps.<name>`, app label = dir name).
- AI sub-apps: `backend/apps/ai/<sub>/` (python path `apps.ai.<sub>`, app label `ai_<sub>`).
- Apps and URLs are auto-discovered — see `contracts/module-contract.md`. Never edit `config/`.

## Auth
- JWT via SimpleJWT. `POST /api/v1/identity/auth/token/` with `{email, password}` → `{access, refresh}`.
- Access token claims include: `tenant_id`, `tenant_slug`, `roles` (role codenames), `perms` (permission strings).

## API conventions
- UUID PKs; `core.TimeStampedModel` adds created_at/updated_at; business models inherit `core.TenantScopedModel` (tenant FK + tenant-scoped default manager via contextvar).
- Error envelope on every non-2xx: `{"error": {"code": str, "message": str, "details": object|null}}` via `core.http.onex_exception_handler`.
  Codes: `validation_error`, `not_found`, `permission_denied`, `auth_failed`, `ai_budget_exceeded`, `conflict`.
- Pagination `core.http.OnexPagination`: `{"count","next","previous","results"}`, page_size default 25, max 100 (`?page_size=`).
- View permissions: `permission_classes = [IsAuthenticated]` plus `rbac.services.ensure_perm(request.user, "<module>.<entity>.<action>")`.
- Tests: Django TestCase; run `python manage.py test apps.<name>` (SQLite; Celery eager mode).

## Async
- Celery + Redis broker; `CELERY_EAGER=1` by default so dev/tests need no Redis (eager mode uses the in-memory kombu transport). `config/celery.py` autodiscovers app `tasks` modules.

## Frontend
- React 18 + TypeScript + Vite 5 · react-router-dom v6 · @tanstack/react-query v5 · axios · zustand · tailwindcss 3.4 · i18next/react-i18next (locales: `en`, `fa` — `fa` renders RTL).
- Shared shell/design system: `frontend/src/core/**`; modules: `frontend/src/modules/<id>/` (see `module-contract.md`).
- API client baseURL `/api/v1`; Vite proxies `/api` → `http://localhost:8000`.

## LLM adapters (`apps/ai/core/llm.py`)
- `LLMAdapter.complete(prompt_id, variables, json_schema=None) -> LLMResult{text, json, input_tokens, output_tokens, model_id, model_version}`
- `get_llm()`: `AI_PROVIDER=mock` (default) → deterministic `MockLLMAdapter` (zero API keys, testable); `AI_PROVIDER=openai` → OpenAI-compatible `/chat/completions` via httpx.

## Env vars (see `.env.example`)
`SECRET_KEY`, `DEBUG`, `POSTGRES_HOST/PORT/NAME/USER/PASSWORD`, `REDIS_URL`, `CELERY_EAGER`,
`CORS_ALLOWED_ORIGINS`, `AI_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`.
