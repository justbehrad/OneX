# OneX — AI Service Contract (FROZEN at Wave 0)

Design rules (non-negotiable):
1. **AI proposes, humans decide.** Every AI-initiated write requires explicit human approval.
2. **Every AI output is traceable**: model, prompt version, data refs, confidence, tokens, latency.
3. **Permission-aware**: the AI layer must never see data its user cannot see.

## Registries — `apps/ai/core/registry.py` (the ONLY AI ↔ module boundary)
```python
register_reader("crm.opportunity", fn)
# fn(user, [object_id, ...]) -> list[dict]: FULL dicts ONLY for ids the user may see.
# Registered by: contacts ("contacts.account", "contacts.contact"), crm ("crm.lead", "crm.opportunity"),
#               projects ("projects.project", "projects.task"), contracts ("contracts.proposal")

register_action("crm.opportunity.update_stage", fn)
# fn(user, object_id, payload) -> dict — whitelisted write; executed ONLY after human approval.

register_capability("predict.win_probability", auto_safe=True, description="...")
# auto_safe=True → analysis result (a score) may be stored without approval.
# Everything else (writes, sends, deletes) requires an approved AIProposal.
```
AI services MUST NOT import module models/ORMs. They read via READERS and write via ACTIONS.

## Permission guard — `apps/ai/core/guard.py`
`resolve_refs(user, data_refs) -> [{"object_type","object_id","data"}]`
- Unknown `object_type` → `PermissionDenied` (envelope code `permission_denied`).
- Ids invisible to the user are dropped by the reader; refs resolving to nothing are dropped.
- Every AI endpoint MUST call `resolve_refs` BEFORE any LLM call.

## Traceability envelope — `apps/ai/core/envelope.py` (EVERY AI response carries one)
```json
{"traceability": {"call_id": "<uuid>", "capability": "summarize", "model_id": "mock-summarizer",
  "model_version": "1.0", "prompt_id": "summarize_v1", "confidence": 0.0|null,
  "data_refs": [{"object_type": "crm.opportunity", "object_id": "<uuid>"}],
  "latency_ms": 12, "input_tokens": 0, "output_tokens": 0, "created_at": "iso8601"}}
```
Services call `trace_envelope(user=..., capability=..., prompt_id=..., data_refs=..., started=..., result=..., confidence=...)` — it stores the `AICall` row and returns the dict. Never build traceability by hand.

## Approval flow (any AI-initiated write)
1. AI creates `AIProposal(status="pending")` → emits `ai.approval.requested`.
2. Human calls `POST /api/v1/ai/agent/approvals/{proposal_id}/approve/` (or `/reject/`).
3. On approve: agent executes ONLY via `register_action` whitelisted functions → `AIProposal(status="executed")` → emits `ai.approval.approved`. On reject → `ai.approval.rejected`.
4. Unapproved proposals are never executed. Endpoints: `GET /api/v1/ai/agent/approvals/` (list pending).

## LLM access
- Always `from apps.ai.core.llm import get_llm` → `get_llm().complete(prompt_id, variables, json_schema)`.
- Prompts: versioned entries in `apps/ai/prompts/registry.py` (`register_prompt(pid, template, version)`); render via `render_prompt(pid, variables)`; `{{ var }}` substitution.
- Default `AI_PROVIDER=mock`: deterministic rule-based outputs — the whole platform runs with zero API keys and is fully testable. `AI_PROVIDER=openai` switches to the OpenAI-compatible adapter.

## FROZEN AI endpoint paths (all responses include `traceability`)
| Endpoint | Body/Query | Response |
| --- | --- | --- |
| `POST /api/v1/ai/summarize/` | `{text}` or `{object_type, object_id}` | `{summary, traceability}` |
| `POST /api/v1/ai/extract/` | `{text, schema: "lead"\|"contact"\|"ticket"}` | `{data, missing_fields, confidence, traceability}` |
| `POST /api/v1/ai/classify/` | `{text, taxonomy: "ticket_type"\|"lead_priority"}` | `{label, scores, traceability}` |
| `GET /api/v1/ai/search/?q=&top_k=` | semantic search, permission-filtered | `{results: [{object_type,object_id,title,snippet,score,url}], traceability}` |
| `POST /api/v1/ai/generate/` | `{intent, context{}}` | `{draft, traceability}` |
| `POST /api/v1/ai/copilot/query/` | `{object_type, object_id, question}` | `{answer, suggestions?, traceability}` |
| `GET /api/v1/ai/prediction/win-probability/?opportunity_id=` | | `{score, factors, traceability}` |
| `POST /api/v1/ai/agent/runs/` | `{goal, object_type?, object_id?}` | run (plan, status `planning`) |
| `POST /api/v1/ai/agent/runs/{id}/execute/` | | run (steps advance; awaiting_approval on propose steps) |
| `GET /api/v1/ai/agent/runs/`, `GET /api/v1/ai/agent/runs/{id}/` | | runs |
| `GET /api/v1/ai/agent/approvals/` | pending AIProposals | list |
| `POST /api/v1/ai/agent/approvals/{id}/approve/` or `/reject/` | `{note?}` | proposal |
| `GET /api/v1/ai/core/calls/` (staff) | filter by capability/tenant | AICall list |

## Cost & budget (W3/C6)
- `apps/ai/core/cost.py`: per-tenant `TokenBudget`; every `AICall` accumulates tokens; over budget → error envelope code `ai_budget_exceeded` (HTTP 429).
