# OneX — Module Contract (FROZEN at Wave 0)

## Backend auto-discovery (implemented in scaffold — modules NEVER edit `config/`)
- INSTALLED_APPS: every `backend/apps/<name>/` containing `apps.py` (`AppConfig(name="apps.<name>", label="<name>")`) plus every `backend/apps/ai/<sub>/` (`name="apps.ai.<sub>"`, `label="ai_<sub>"`).
- URLs: every app containing `urls.py` is mounted. Top-level apps → `/api/v1/<dir>/` unless the urls module defines `prefix = "x"` → `/api/v1/x/`. AI sub-apps → `/api/v1/ai/<dir>/`.
- Celery autodiscovers `apps.<name>.tasks` / `apps.ai.<sub>.tasks`.
- Frontend: `core/registry.ts` reads `frontend/src/modules/*/index.tsx` via `import.meta.glob`.

## Manifest — every module ships `backend/apps/<name>/manifest.json`
```json
{"id": "crm", "name": "CRM", "version": "0.1.0", "status": "mvp",
 "permissions": ["crm.lead.view", "crm.lead.create", "crm.lead.update", "crm.lead.delete",
                 "crm.opportunity.view", "crm.opportunity.update"],
 "events_emitted": ["crm.lead.created"],
 "events_consumed": ["ai.prediction.ready"],
 "ai_capabilities_used": ["predict.win_probability", "copilot.query"]}
```
- `status`: `"mvp"` or `"post-mvp"` (post-MVP modules ship as scaffolds only).
- Permission codename format: `<module>.<entity>.<action>`, actions: `view|create|update|delete|manage`. Role permissions support fnmatch wildcards (`"crm.lead.*"`, `"*.view"`, `"*"`).
- `GET /api/v1/platform/permissions/` aggregates all manifests; `GET /api/v1/platform/modules/` lists them.

## DRF conventions
- ViewSets + DRF routers. List endpoints support `?q=` (icontains) plus documented exact filters.
- Tenant scoping is inherited from `TenantScopedModel` (default manager) — do not filter manually.
- Permissions: `permission_classes = [IsAuthenticated]` + `rbac.services.ensure_perm(request.user, "<module>.<entity>.<action>")` per action (raises → error envelope `permission_denied`).
- Serializers: explicit field lists; ids are UUID strings.
- Every mutating view should append to the audit trail via `apps.audit.services.record(...)` when meaningful (create/update/delete of business objects).

## Frontend module contract — `frontend/src/modules/<id>/index.tsx` default export
```tsx
import LeadsPage from "./pages/LeadsPage";
import LeadDetailPage from "./pages/LeadDetailPage";

export default {
  id: "crm",
  nameKey: "modules.crm.name",
  icon: "crm",
  nav: [
    { path: "leads", labelKey: "modules.crm.leads" },
    { path: "pipeline", labelKey: "modules.crm.pipeline" },
  ],
  routes: [
    { path: "leads", element: <LeadsPage /> },
    { path: "leads/:id", element: <LeadDetailPage /> },
    { path: "pipeline", element: <PipelinePage /> },
  ],
};
```
- `App.tsx` mounts module routes under `/<module.id>/<path>`; nav links resolve to the same.
- i18n: `frontend/src/modules/<id>/i18n/en.json` + `fa.json`, keys namespaced `modules.<id>.*`; core merges them via glob (RTL applied automatically for `fa`).
- UI: Tailwind utilities + core primitives (`Button, Card, Badge, Input, Modal, PageHeader, EmptyState, Spinner, PermissionGate, AIPanel`) and react-query CRUD hooks from `core/api/hooks.ts` (`createCrudHooks("<resource>")`).
- UI slot (frozen): AI panel on any record detail page: `<AIPanel object_type="crm.opportunity" object_id={id} />`.

## FROZEN core endpoint paths (implemented by owning agents, consumed cross-module)
- `POST /api/v1/identity/auth/token/`, `POST /api/v1/identity/auth/token/refresh/`, `GET|PATCH /api/v1/identity/auth/me/`, `POST /api/v1/identity/auth/password/`
- `GET /api/v1/platform/health/`, `GET /api/v1/platform/modules/`, `GET /api/v1/platform/permissions/`
- `GET /api/v1/reporting/summary/` → `{"metrics": [{"id","label","value","unit"?}]}`
- `GET /api/v1/search/?q=` → `{"results": [{"object_type","object_id","title","snippet","url","perm_codename"}]}`
- AI endpoints — see `contracts/ai-contract.md`.
