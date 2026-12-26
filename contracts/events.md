# OneX — Event Bus Contract (FROZEN at Wave 0)

## Envelope
```json
{"id": "<uuid>", "name": "crm.lead.created", "tenant_id": "<uuid|null>", "actor_id": "<uuid|null>",
 "occurred_at": "iso8601", "correlation_id": "<uuid|null>", "payload": {}}
```

## Publishing (the ONLY way modules emit side effects)
```python
from apps.events.bus import publish
publish("crm.lead.created", payload={"title": lead.title}, object=lead)
# tenant/actor resolved from request context automatically; `object` adds {"id": "<pk>"} to payload.
```

## Dispatch
- `publish()` persists an `EventOutbox` row, then dispatches Celery task `apps.events.tasks.dispatch_outbox` (eager mode → synchronous; broker down → row stays `pending`, replayable).
- Handlers are resolved via `apps.events.registry.subscribe(pattern)` (fnmatch, e.g. `"crm.lead.*"`).
- Handler signature: `def handler(event: dict) -> None`. One failing handler does not block others; failing rows retry (max 3 attempts) then mark `failed`.
- Handlers MUST be idempotent (dedupe on `event["id"]` where side effects matter).
- Register subscribers in `apps/<app>/events.py` and import it from the app's `AppConfig.ready()`.

## FROZEN event names (MVP)
| Event | Emitted by | Consumed by |
| --- | --- | --- |
| identity.user.created | identity | — |
| contacts.account.created / updated, contacts.contact.created | contacts | notifications, search, rag |
| crm.lead.created / qualified / converted / classified | crm | search, rag, notifications |
| crm.opportunity.created / stage_changed / won / lost | crm | rag, prediction |
| projects.project.created, projects.task.created / completed | projects | search, rag, notifications |
| contracts.proposal.created / sent / accepted / rejected, contracts.contract.created | contracts | search, rag |
| workflow.run.awaiting_approval | workflow | notifications |
| documents.document.created | documents | search |
| ai.prediction.ready | ai/prediction | **crm (sets Opportunity.probability)** |
| ai.approval.requested / approved / rejected | ai/agent | notifications |
| ai.agent.run.started / awaiting_approval / completed | ai/agent | notifications |
| notifications.notification.created | notifications | — |

- Audit trail is NOT an event: write directly via `apps.audit.services.record(...)`.
- Payload convention: ids as UUID strings; never embed full objects; always include the entity `id`.

## CRM consumer note (frozen interface)
CRM registers (in `apps/crm/events.py`): `@subscribe("ai.prediction.ready")` → `payload["object_type"] == "crm.opportunity"` → set `Opportunity.probability = payload["probability"]` (prediction is `auto_safe`, no human approval needed for storing a score).
