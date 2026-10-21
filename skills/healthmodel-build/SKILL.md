---
name: healthmodel-build
description: "Handle standalone metric, KQL or PromQL measurement questions; turn accepted health intent into reviewable Bicep/ARM or Terraform AzAPI configuration; or apply an already reviewed exact-operation artifact with separate explicit user approval. Queries are read-only, authoring and signal proposals do not execute writes, and apply is independently gated."
---

# Build health model signals and configuration

## Select the branch and effect boundary

- **Measurement/query:** start from a measurement question and its source, scope and window. No brief, accepted intent or prior planning session is required for a standalone query.
- **Configuration authoring:** start from accepted intent and a specific requested change. Return reviewable configuration and proposed operations only.
- **Approved application:** start from an already reviewed exact-operation artifact and separate explicit user approval. No prior planning or build session is required. Follow [Apply reviewed changes](#apply-reviewed-changes) and [operation checks](references/operations.md) before any write.

Intent acceptance, scope consent, exact-operation approval and execution evidence are separate. Selecting this skill, accepting a brief, citing a source or approving read access does not approve writes. Drafting, validation and signal proposals never execute Azure writes.

Use only already available authenticated interfaces within the agreed scope. Measurement queries must be read-only by effect, regardless of HTTP method. A probe that can mutate business or measurement state is not a read-only check: keep it proposal-only until the user separately approves its exact target and effects, then use the approved-application gates. Do not auto-install, restore providers/modules, log in, repair authentication, grant access or run cleanup.

Read only the branch and local references needed for the request. There is no mandatory branch sequence.

For model-linked work, preserve accepted model purposes, team/organizational/legal ownership boundaries and platform/workload roles. These are planning metadata, not native resource kinds or schema properties. Shared AKS cluster health stays in the platform owner's model; workload models keep workload-specific health/flows and reference the platform model without duplicating cluster-health ownership. Retain distinct workload-specific roles of the same Azure resource. A standalone query or unrelated routine edit needs no new brief or diagram.

Establish consent and required caller/model access for each affected model and scope separately, including referenced read targets. A boundary, diagram, nesting reference or another model's approval grants no access across teams, organizational units, legal or tenant scopes. Unknown owners, targets, consent, access or selected contracts stay explicit source-backed gaps; affected links/operations are unverified and non-executable. Query results do not accept changed intent or authorize writes.

## Measure or propose signals

1. Establish the measurement question, source/resource/workspace, scope, time window, units, grain and dimensions. Ask only for missing facts required to avoid ambiguity.
2. Run or draft using documented query surfaces only: `az monitor metrics list`, `az monitor log-analytics query`, or an authenticated documented PromQL endpoint. Use [metrics](references/metrics.md), [KQL](references/kql.md) or [PromQL](references/promql.md). If execution is unavailable, return the exact unexecuted query and the verification gap.
3. For each result, report: full query/selection, full scope ID, time window or instant, filters/dimensions, units (`dataUnit` or native unit), effective grain/step, row-or-series cardinality, one numeric record used for evaluation, caller/model identity, warnings/errors, and gaps. Where native signal query contracts require one numeric record, enforce exactly one. If multiple records are returned, treat it as a verification gap because Azure uses the first silently. Distinguish measured zero from empty, null, partial, denied, fallback, and unexecuted outcomes. Check telemetry coverage before interpreting zero as healthy. Supplied results remain supplied, not new execution. Never invent telemetry.
4. Model signal proposals need user-accepted intent, but no specific skill or file. Apply the [intent gate](#establish-accepted-intent-and-scope) to new or changed health meaning.
5. For proposal payloads, read [bindings](references/signals.md). Return a named native definition/instance proposal with API-valid names and bindings, intended health meaning, unresolved checks, and consumer impact for shared definitions. Any unresolved required name stays an explicit gap, not executable output.
6. Identify state-changing probes and their exact targets and effects separately. Proposing or validating a signal does not authorize such a probe.

## Author configuration

### Establish accepted intent and scope

- Accept intent from conversation context or any user-provided file.
- When a brief is designated for model-linked work, carry its path through the handoff and use it for bounded progress/evidence updates. Consume supplied flow objectives, alert placements and verified rule references without inventing missing choices or new native schema properties. Their presence or row Status does not establish intent acceptance.
- If intent sources conflict, ask which source is authoritative before authoring. Missing, ambiguous or conflicting evidence may remain in a draft, but resolve it or obtain explicit user confirmation before accepting affected intent. Keep any unresolved observation gap explicit.
- Treat changes to model/ownership boundaries, nesting, thresholds, rollup, impact logic, or entity/signal health semantics as changed health meaning. Require user acceptance of the updated intent for each affected model before authoring those semantic changes.
- For cosmetic renames or writable-field edits that do not change health meaning, reuse accepted intent and the specific request.
- If accepted intent is missing for a new model, new scope, or changed health meaning, stop and report the gap.
- Access permission or a "build it" request is not acceptance of unseen intent.

Then fix the operating scope:

- establish each target model, tenant, subscription, resource group and referenced model ID, with independently agreed scope and required access
- read current affected configuration when the change depends on existing writable state
- identify missing fields or evidence that block a safe update

### Produce the proposal

Use a selected supported contract for each changed operation and record its API version. Keep fields valid for that version.

Read only the guide sections needed for the change:

- [Contract selection](references/contract.md#select-the-contract)
- [Entities and relationships](references/contract.md#model-and-relationships)
- [Nested model-resource references](references/contract.md#nested-health-models)
- [Rollup and impact](references/contract.md#rollup-and-impact)
- [Custom signal groups](references/contract.md#custom-signal-groups)
- [Signal bindings](references/contract.md#integrate-signal-bindings)
- [Bounded edits and removals](references/contract.md#bounded-edits-and-removals)

Preserve repository conventions:

- Keep the project’s current supported format instead of forcing a format migration.
- If an output is generated, edit the declared source inputs and run the project’s declared generator path. Do not bypass with hand-authored replacement artifacts.
- Use provided signal instance names from accepted inputs or current readback. Do not invent or silently rename signals. Include all affected references and group memberships when renaming.
- Preserve unrelated writable fields. Use explicit removals when requested. Omission is not a reliable removal method.
- Keep identity/authentication assumptions explicit and separate from ordinary model edits.

For a new Bicep model, [templates/main.bicep](templates/main.bicep) is optional starter structure only.

### Check and hand off

- Validate every emitted Bicep/JSON path, nesting, and value type against the selected writable request schema.
- Run available local structural checks for emitted artifacts.
- If a required check is unavailable or fails, report it and mark related operations non-executable.
- Keep relationship direction and endpoint mapping evidence-grounded. If ambiguous, report a blocking gap instead of guessing.
- For nesting, bind a local entity to the exact referenced model resource under the selected API/format contract. Its contribution is the referenced root state, not an ARM model hierarchy or a relationship between endpoints in different models. Keep unknown links non-executable and report self/circular proposals as gaps. A reference is not evidence of source-model health or permission.

Return:

- configuration paths or bounded diff
- proposed operations in dependency order, grouped by affected model/scope, with exact target IDs, operation type, selected API version, and expected effects
- deployment scope/mode and resolved parameters where relevant
- preconditions for each target (reviewed baseline/readback source and observation time, or "must not exist" for new targets)
- missing inputs or checks that block execution
- unresolved targets or placeholders marked as non-executable
- identity/authentication changes and removals listed separately from ordinary edits

An unchanged artifact does not prove target state drift has not changed. The operation list is for review. It is not write approval.

## Apply reviewed changes

1. Start only from a reviewed artifact that lists tenant, subscription, full resource IDs, referenced content, parameters, each operation, and expected effects, and from explicit user approval of that exact set. If any part of that exact approval is missing, stop and wait. Brief acceptance, broad "build and apply", another model's review, or approval of a different operation set is not consent. For multi-model work, check accepted intent, scope consent and exact-operation approval separately for each affected model/scope. Approval for one does not cover another.
2. Use only already available authenticated interfaces. No auto-install, login repair, retries, rollback or cleanup. Grants, deletes, annotations, discovery writes, explicit external reports, state-changing probes and unrelated resource effects are separate writes that each need explicit user approval and are never implied by model update approval. Use [operation checks](references/operations.md) for execution syntax and validation boundaries.
3. Immediately before each write, recheck caller identity, tenant/subscription, explicit per-call scope, current target preconditions, and approved artifact identity. Pass approved tenant, subscription, and full resource IDs explicitly on each call, and reject any scope mismatch. Denied, partial, or uncertain precondition reads block the write. Any change in artifact, params, scope, effects, or drift requires renewed explicit approval. Check required referenced-model access without silently expanding scope or granting permissions; unknown access blocks the affected operation.
4. Execute only the approved subset. If approval is partial, run only that subset. If approval is withdrawn or changed after writes begin, stop further writes and report completed operations. Do not run unapproved diagnostic or probing writes. On any operation failure or uncertain response, stop further writes and reconcile read-only.
5. After writes, read back affected native configuration and compare against the reviewed expected state for the same scope, including intended entities, relations, signals/groups, bindings, and preserved unrelated writable fields. If mismatched, stop further operations, report diffs by resource ID, and wait. Do not autocorrect. For other separately approved effects, reconcile against their documented native readback rather than assuming a model-configuration read proves them. If operation completion or evaluated status is pending, report unknown until confirmed by attributable readback evidence.
6. Report actual outcomes as success, failure, unknown, or partial, plus source timestamps/windows and remaining verification gaps. Report denied, throttled, truncated, or partial reads and writes explicitly as unverified coverage where applicable. Provisioning or request success alone is never proof of configuration match or evaluated health. Keep approval and readback evidence needed for verification in a short clause with source, scope, caller identity, and time.

## Preserve source provenance

- When a brief, entity plan or other source-backed intent is supplied, preserve its source IDs (for example `S1`, `S2`), labels, locator/version references and entity derivations in human review artifacts. Follow the [planning-owned brief contract](../healthmodel-plan/templates/brief.md) for shared records. Accessible paths/files/URLs can replace copied contents; read relevant material before relying on it. Full Azure resource IDs suffice for identity, with decision-relevant facts, scope/consent, rationale and evidence rather than property dumps. Do not invent native API properties to carry citations.
- Keep originals unchanged. Do not invent unavailable source content or locators, or present a summary as a quotation. Preserve source revision/time and distinguish supplied facts, observed results and proposals/inferences. Record actual timezone-bearing referenced/collected-at time separately from original source/event time. For each material input/decision, retain attribution, S-ID, actual available input/decision time and separate recorded-at time; unknown original time or timezone stays explicit, never backdated from capture time.
- When retaining new material, assign a new unique number and descriptive label without renumbering supplied IDs. Keep existing citations resolvable and retain version identity when a cited source changes. Do not copy sensitive originals without agreement; exclude credentials and record redaction without copying secrets.
- A source citation is provenance, not intent acceptance, approval, query execution or proof of health. New evidence that changes accepted health meaning makes that intent pending again.
- For model-linked work using a designated brief, update affected rows there with progress, blockers and attributable evidence; do not create a competing status document. Use its Status vocabulary (`new`, evidence-backed `done`, `problem: <concrete reason>`) in every item table. Classify gaps as `research/lookup` or `user input` under the shared contract. Preserve unrelated content, model/ownership boundaries, diagram and model/entity/source identities; any requested diagram refinement stays top-to-bottom and consistent with the entity plan. Changed meaning stays pending user acceptance. Completion of a query, proposal or applied operation is not accepted intent, operation approval or observed health. If the brief is unavailable or unwritable, report the unsaved update and reason, not successful persistence or a replacement artifact. A standalone answer without a designated brief needs no new brief or findings index.
