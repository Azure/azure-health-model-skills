---
name: healthmodel-analyze
description: "Retrieve scoped Azure resource topology, health-model configuration, current state and retained history, or diagnose an existing model/entity, with explicit evidence, freshness and coverage limits."
---

# Analyze health

Return observation-only facts when requested, or an evidence-linked diagnosis when requested. Use supplied evidence first. Either task works independently, without another installed skill, a new brief or a planning interview.

## Scope and read boundary

1. Identify the requested target, scope and time window from supplied context. Ask only for conclusion-changing missing identifiers or time bounds required for live reads. Never broad-scan or diagnose guessed targets.
2. For live reads, keep tenant, subscription, model/resource IDs, entity identity and window explicit. Use existing available tools and authentication plus documented read operations only.
3. Retrieve only conclusion-changing facts needed for the request. Use [resources and relationships](references/discovery.md) for scoped topology/configuration, [existing alert rules](references/discovery.md#existing-alert-rules) for a requested rule lookup supporting a supplied objective/placement, and [state and history](references/history.md) for evaluated status and retained history. A rule lookup needs neither diagnosis nor a new brief; when a brief is designated, return evidence and coverage to its affected alert/gap rows.
4. Judge read versus write by operation effect, not HTTP verb. A query POST can be read-only; any mutating Azure effect is out of scope. No configuration authoring, telemetry-query design, deployment, repair, role grants, login, extension/tool installation or Azure writes.
5. Complete pagination inside scope. Report denied, failed, throttled, truncated, partial, missing and empty outcomes distinctly, including how they limit confidence. Empty means no match in the examined scope/filter, not an absent workload or complete coverage. If live access is unavailable, answer from supplied evidence and label unobserved facts.
6. Return full resource IDs, entity/model identity, source, scope, original timestamps/time window, collection time and material gaps. Keep observed, user-stated, factual-from-source and inferred statements distinct.

### Platform, workload and nested-model boundaries

Recognize supplied model purposes, owners and platform/workload roles as planning metadata, not Azure resource kinds or observed health. Distinct team, organizational-unit and legal boundaries keep separate models; an owner may have several models. A shared AKS platform model owns cluster health, while workload models retain their workload-specific health/flows and reference platform health without duplicating its ownership. Preserve valid distinct roles of the same Azure resource.

In [native nesting](https://learn.microsoft.com/azure/azure-monitor/health-models/concepts#nested-health-models), a local Azure resource entity references another model resource; its contribution is that model's root health, combined through the consuming model's configured relationships, impact and dependencies. It is not an ARM model hierarchy or a native relationship whose endpoints cross models. Verify the selected contract and actual binding/rollup before claiming a contribution.

Trace a referenced source model only when its exact ID, tenant/subscription scope, read consent and required access are explicit. A reference or diagram proves neither authorization nor source-model health. Do not broad-scan to resolve an unknown target or silently expand access across team, organizational, legal or tenant boundaries. Stop at an inaccessible or unapproved source-model boundary and report the missing owner, ID, consent, access or contract as a gap; continue only with evidence already available in the authorized scope. Flag self/circular references as gaps without asserting service guarantees.

Attribute the consuming entity's status and each source model/root observation separately. Preserve each model's non-empty errors, freshness basis, original timestamps/windows, collection time, identity and coverage limits; do not replace source-model evidence with a fresh consuming-model read. A current reference does not prove historical nesting, source health, permission or causation.

## Status evidence

Apply these guards whenever reporting evaluated status, including observation-only answers:

1. Read evaluated health status `error` fields. List any non-empty `error` values first in the output, before `healthState` and `value`. Do not infer health from `healthState` when an error is present.
2. Compute freshness from `reportedAt`, configured refresh interval and current time. State age and basis. If required timestamps or refresh settings are unavailable, state freshness as unknown.
3. Label three evidence layers: (1) provisioning/configuration state, (2) monitoring configuration/coverage and (3) evaluated health status (`healthState`, `value`, `reportedAt`, `error`). Include what was observed for each layer and what remains unobserved.
4. Separate caller samples from model-identity access results within each layer. Caller success or provisioning Succeeded does not prove evaluation or model-identity access.

When a claim depends on telemetry query design, execution details, units, dimensions, aggregation behavior, result cardinality or measurement source identity, require explicit evidence for those properties. Empty, null, partial or fallback-zero results do not establish a verified numeric measurement. For multiple records, verify the expected cardinality/grain rather than treating them as one measurement. An unexecuted query is not measured evidence. Without the required evidence, mark numeric and query-dependent claims unverified.

## Observation-only

Return the requested resource, relationship, configuration, state or history facts with their sources and gaps. Do not infer causes, start a diagnosis or require intent acceptance. Label relationship provenance and preserve independently evaluated entities even when they share a resource.

Current configuration cannot establish past configuration. Current-health and history views update independently and may briefly disagree; return both with their original times and gaps rather than choosing a winner.

## Diagnosis

Diagnose only the identified existing model/entity within the requested scope/window:

1. Trace contributing signals and dependencies through configured thresholds, rollup and impact, including nested root-state contributions only within the authorized model boundaries above. Distinguish evaluated Unhealthy from broken measurement. Unknown is not evidence of Healthy or Unhealthy. For health objectives, Degraded does not count as downtime. Inspect group `unresolvedMembers`/`ignoreUnknown`: ignored members can mask gaps.
2. When exact threshold/aggregation boundaries matter, resolve the [selected API-version contract](https://learn.microsoft.com/rest/api/health-models/entities/get#signalaggregationgroup). Disclose conflicting published descriptions; do not assume inclusivity.
3. For changes, align state, configuration and measurement timestamps. Use a separate attributable source for configuration changes, not a health timeline alone. Nearby deployments do not establish causation.
4. Service history retains 30 days. If the requested window starts more than 30 days before the current UTC time, state that history before that cutoff is unavailable and limit conclusions to the retained period. Current/history views update independently; preserve disagreements and their times.
5. Check external-report expiry. Removal or recalculation does not prove recovery.

Finish with an evidence-linked explanation, uncertainty and the next discriminating check. A new measurement/query design is an evidence gap, not permission to construct queries or change configuration. Recommendations do not authorize repairs or application.

## Sources and retention

Reuse supplied source IDs and labels without renumbering them. Number and descriptively label newly recorded/shared evidence with stable, unique IDs such as `S1`, `S2`, choosing unused numbers. Keep different sources distinct even when their titles match.

For shared records, follow the [planning-owned brief contract](../healthmodel-plan/templates/brief.md). Retain the original path, URL or message reference and precise locator/version. Accessible file/path references can replace copied contents; read relevant material before relying on it. Full Azure resource IDs suffice for identity, with decision-relevant facts, rationale, scope/consent and evidence, not property dumps. Do not invent locators, inaccessible content or quotations. Mark unavailable material as not read and keep gaps explicit. Preserve originals and cited versions. Minimize sensitive data, do not copy sensitive originals without agreement, and exclude credentials.

Record actual timezone-bearing referenced/collected-at time separately from original creation/event/version time or observation window. For each material user input/decision, keep attribution, S-ID, actual available input/decision time and separate recorded-at time. Unknown original time or timezone stays explicit; collection time cannot recover historical message time. Changed versions and later observations get new S-IDs linked to earlier evidence, not replacement historical claims.

Citations establish provenance, not health, truth, query execution, accepted intent or permission. Keep conflicting claims with both sources and their scopes/times rather than silently resolving them. Draft evidence gaps are allowed; accepting affected plan intent requires evidence resolution or explicit user confirmation. Record any such confirmation as numbered, labeled user evidence, not proof that an observation was measured.

For model-linked work using a designated brief, save task-relevant progress, blockers and evidence to that same document's affected rows. Otherwise save plain notes/native results only when the user asks to retain them or an unresolved investigation's next check depends on them. Retain source, scope, original time/window, collection time, caller/model identity and gaps. A standalone answer without a designated brief needs no file, compulsory report or findings index.

Use the shared Status vocabulary (`new`, evidence-backed `done`, `problem: <concrete reason>`) in every item table and classify gaps as `research/lookup` or `user input`. Preserve unrelated content, model/ownership boundaries, diagram and model/entity/source identities; any requested diagram refinement stays top-to-bottom and consistent with the entity plan. Append evidence without silently accepting or changing intent; changed health meaning remains pending user review. Row completion, intent acceptance, operation approval and observed health remain separate. If the brief is unavailable or unwritable, report the unsaved update and reason without claiming persistence or creating a replacement. Azure access stays read-only by effect even during a local document edit. Brief and entity-plan structure belongs to planning; do not duplicate its template here.
