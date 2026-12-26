# Contract 03 — Module Contracts (FROZEN v1.0.0)

Status: FROZEN. Changes require a Contract Change Request (AGENTS.md §6).

## REST conventions (all apps)
- Base path: `/api/v1/<PREFIX>/` — `PREFIX` declared in each app's `api.py` (auto-mounted by `config/urls.py`).
- Auth: `Authorization: Bearer <JWT>` (SimpleJWT). Tenant resolution: `X-Tenant-Slug` header or JWT claim (W1-A2 middleware).
- Success envelope: `{"data": ..., "meta": {...}}`. Error envelope: `{"error": {"code": "...", "message": "...", "detail": {...}}}` with proper HTTP status.
- Pagination: `?page=&page_size=` (max 100) → meta `{page, page_size, total}` via `core.common.pagination.StandardPagination`.
- Filtering: exact fields as query params; free-text via `?q=`.
- **Every mutating endpoint MUST call `core.common.permissions.require_permission(actor, "<codename>")`.**

## Permission codename catalog (authoritative)
Format `<domain>.<resource>.<action>`. Actions: `read`, `create`, `update`, `delete` + specials.
Role permission strings support wildcard `"*"`. Platform admins bypass all checks.

| Domain | Codenames |
| --- | --- |
| core.identity | identity.user.read / create / update / deactivate / invite |
| core.tenancy | tenant.read / update; tenant.create (platform admin only) |
| core.rbac | rbac.role.read / create / update / delete / assign |
| core.org | org.unit.read / create / update / delete / move |
| contacts | contacts.account.read / create / update / delete; contacts.contact.read / create / update / delete; contacts.activity.read / create / update / complete |
| workflow | workflow.definition.read / create / update; workflow.instance.start / read / advance; workflow.approve |
| notifications | notifications.notification.read; notifications.preference.update |
| reporting | reporting.definition.read / create / update / delete; reporting.run.create / read |
| documents | documents.document.read / create / delete |
| audit | audit.event.read |
| webhooks | webhooks.endpoint.read / create / update / delete; webhooks.delivery.read |
| crm (W2) | crm.deal.read / create / update / delete / stage_change; crm.forecast.read |
| projects (W2) | projects.project.read / create / update / delete; projects.task.read / create / update / transition / assign |
| contracts (W2) | contracts.contract.read / create / update; contracts.contract.activate; contracts.version.create |
| search (W2) | search.global.read |
| ai (W3) | ai.summarize.run; ai.extract.run; ai.classify.run; ai.rag.ingest; ai.rag.query; ai.copilot.use; ai.predict.run; ai.orchestrator.run; ai.approval.decide; ai.audit.read |

## Service interfaces (import lazily inside functions)

```python
# core.rbac.services (W1-A3)
require_permission(actor, codename: str, scope=None) -> None   # raises PermissionDenied

# core.workflow.services (W1-A6)
start_workflow(tenant, actor, code: str, related_type: str, related_id: int) -> WorkflowInstance
advance(instance, actor, decision: "approve" | "reject", note: str = "") -> WorkflowInstance

# core.notifications.services (W1-A7)
request_notification(tenant, recipient_user_id, subject, body, channel="inapp", meta=None)

# core.documents.services (W1-A9)
store_document(tenant, actor, title, doc_type, file) -> Document

# core.events (W1-A11)
publish(name, payload, *, tenant_id, actor_user_id=None, correlation_id=None)
subscribe(event_name_or_pattern, handler)   # handler(envelope: dict)

# apps.crm.services (W2-B1)
change_stage(deal, actor, stage) -> Deal    # emits deal.stage_changed
forecast(tenant, actor, horizon_days=90) -> dict

# apps.projects.services (W2-B3)
transition_task(task, actor, status) -> Task

# apps.contracts.services (W2-B5)
activate_contract(contract, actor) -> Contract   # starts workflow code "contract-approval"

# apps.search.services (W2-B7)
global_search(tenant, actor, q: str) -> dict   # grouped, permission-filtered results
```

## Frontend conventions
- API client: `frontend/src/lib/api.ts` (axios, base `/api/v1`, injects JWT, unwraps `{data, meta}`, normalizes errors to `{code, message}`).
- Modules self-register: `src/modules/<name>/nav.ts` (default export `{ label, path }`) and `src/modules/<name>/routes.tsx` (default export a `<Route>` element) — discovered by the shell via `import.meta.glob`.
- Server state via React Query; styling via Tailwind; route guards via `RequireAuth`.
