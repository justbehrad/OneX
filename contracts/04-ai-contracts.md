# Contract 04 — AI Service Contracts (FROZEN v1.0.0)

Status: FROZEN. Changes require a Contract Change Request (AGENTS.md §6).

## Traceability envelope (mandatory on EVERY AI result)

```json
{
  "request_id": "uuid",
  "data_refs": ["document:12", "contact:88", "deal:31"],
  "model_id": "heuristic/stub-v1",
  "model_version": "1.0.0",
  "prompt_id": "summarize.v1",
  "confidence": 0.0,
  "created_at": "ISO-8601",
  "warnings": []
}
```

No AI response may be persisted, rendered or acted upon without its envelope. The envelope dataclass lives in `ai/common/envelope.py` (orchestrator-owned) — import it, never redefine it.

## Hard rules
1. **AI proposes, humans decide.** Any AI output that writes business data must create an approval request (W3-C5) and is applied only after a human grants it (`ai.approval.decide`). Read-only AI (summaries, suggestions, search) needs no approval but MUST be labelled as AI-generated in the UI.
2. **Permission-aware reads.** AI services fetch business data ONLY through `PermissionAwareReadApi` (interface in `ai/common/read_api.py`, implemented by W3-C6 governance): `query(tenant_id, actor, resource, filters, limit)` returns only rows the actor may read, with provenance. Direct ORM imports of business apps inside `backend/ai/*` are FORBIDDEN (parallel-wave fallbacks must be marked `# TODO(W3-C6)` and reported as deviations).
3. **No provider keys in code.** Providers are adapters behind `ai/common/provider.py` registry; selection via env `AI_PROVIDER` (`stub` default — deterministic and test-friendly; `openai_compatible` optional, registered by W3-C6 without hardcoding keys).
4. **Modules never call AI directly.** Business modules expose events and service APIs; AI is consumed via REST `/api/v1/ai-*/` endpoints or orchestrator tools.

## Service contracts

```python
# SummarizationService (W3-C1)
summarize(tenant, actor, data_refs: list[str], options: dict) -> AiResult

# ContentGenerationService (W3-C1)
generate(tenant, actor, template: str, variables: dict) -> AiResult
# templates: crm_followup_email, meeting_notes, task_description

# ExtractionService (W3-C2)
extract(tenant, actor, text: str, schema: str) -> AiResult
# schemas: contact_card, account_card, contract_terms

# ClassificationService (W3-C2)
classify(tenant, actor, text: str, taxonomy: str) -> AiResult
# taxonomies: ticket_category, lead_priority

# RagService (W3-C3)
ingest(tenant, actor, document_ref: str) -> dict    # chunk + embed + store
query(tenant, actor, question: str, top_k=5) -> AiResult   # hits with document provenance

# PredictionService (W3-C4)
predict(tenant, actor, resource: str, resource_id: int) -> AiResult
# resource: "deal" -> deal_win_probability; "account" -> account_churn_risk

# CopilotService (W3-C4)
turn(tenant, actor, message: str, conversation_id: str | None) -> {
  "answer": str, "envelope": AiEnvelope, "proposed_actions": [ {type, payload} ], "data_refs": []
}
# proposed_actions are NEVER auto-applied; the UI renders them and the user executes them
# through the normal module API (human decides).

# AgentOrchestrator (W3-C5)
run_plan(tenant, actor, goal: str) -> AgentRun     # read tools auto-run; write tools -> ApprovalRequest
decide_approval(actor, approval_id: int, grant: bool, note: str) -> AgentRun
```

## Governance (W3-C6)
- `PermissionAwareReadApi` implementation + `AiAuditEvent` log (actor, service, prompt_id, data_refs, latency, outcome for every AI call).
- Eval harness + golden sets in `backend/ai/evals/`.

## Events (see Contract 02)
`ai.request.created`, `ai.result.ready`, `ai.approval.requested`, `ai.approval.granted`, `ai.approval.denied`.
