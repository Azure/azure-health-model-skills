# Evaluation contributor instructions

This surface is intentionally scoped to one real-agent live Azure case only.

## Contract

- Keep exactly one case: `tests/evals/waza/tasks/live-healthmodel-lifecycle.yaml` with its rubric.
- Do not add synthetic fixtures, offline suites, corpus counters, or multi-case framework layers.
- Lifecycle proof is evidence-based, not narrative. Require structured Azure/tool readbacks for create, verify, modify, verify, delete, and final absence.
- The run must own its temporary full ARM ID, fail on ownership collision, and report truthful cleanup/absence gaps on failure paths. Root/tag lifecycle proof is not evaluated entity-health proof.
- Existing HelloAgents application resources are read-only. Writes are allowed only for the run-owned temporary model lifecycle.
- Runtime evidence stays in local ignored `.waza/` outputs and must not be committed.
- Local schema/syntax validation and default refusal behavior are not proof of live Azure execution quality.

## Small runbook

1. Validate raw schema with `npm run eval:validate`. Local `prepare` binds the one case and writes pending operation/delete approval; validate it with `npm run eval:validate -- --run-dir <directory>`.
2. `npm run eval` always refuses. Pre-execution resource-scope guard **code integration**, guarded launch, artifact persistence and ownership-safe failure/interrupt reconciliation are missing. No flags or repository JSON can enable it. Do not execute prepared tasks directly.
3. External prerequisites are separately unverified: dedicated test RG, restricted noninteractive identity and permitted tenant/subscription/scope. Exact operation and separate delete approval are required. Do not create cloud resources, credentials or IAM, or perform login here.
4. Use `healthmodel-build` and its Apply reviewed changes branch for exact-approved writes. Configuration authoring and signal proposals remain proposal-only; measurement queries are read-only. Require actual invocation and artifact-read evidence, not just a configured skill catalog.
5. Keep `proof.mjs` as the single structured checker, invoked by native `program` artifact verification. Read candidate stdin asynchronously and bind it to persisted `final_output`. Native `tool_constraint` checks tool usage because the pinned schema rejects the implemented `tool_calls` type. Do not reintroduce inline keyword assertions.
6. Missing/empty/invalid result, transcript, session log or canonical tool events is failure. Pair native starts/completions by call ID; never infer MCP arguments from legacy `tool_calls` JSON. Receipt statuses/timestamps and narrative cannot override actual HTTP responses.
7. The proposed 1800-second ARM/polling budget is not proof of timely completion. Cleanup on timeout/interrupt is not implemented. Never improvise deletion, adopt a pre-existing model, or report unknown absence as success.
8. Preparation stays pending. Review the complete compact `review.json` (scope/operations/bodies, `operationHash`, approval), not the controller's duplicated prompt. After exact-operation review, `approve-local` regenerates that file and binds separate lifecycle/delete decisions, stable hash and `approvedAt` into approval, controller contract and task. It must refuse existing execution artifacts. Verify the same visible approval before native evaluation/task/session start and full returned review projection, not just its path/hash. Accept equivalent JSON key ordering and complete supported numbered views; reject partial/stale reads. This is local attestation only, never independent permission or live admission.

## How to evolve this surface

- To improve the current case, update prompt, rubric, and receipt checks together so grading stays grounded in structured evidence.
- To add a future real case, add one explicit task+rubric pair with the same ownership, isolation, and evidence contract. Do not add generic abstraction layers first.
