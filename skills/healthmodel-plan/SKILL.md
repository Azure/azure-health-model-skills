---
name: healthmodel-plan
description: "Explain Azure Monitor health-model concepts, or turn architecture, user concerns, user and system flows, ownership boundaries and shared material into a brief with a high-level Mermaid diagram and source-backed platform/workload entity plan."
---

# Health model plan

## Goal
Explain health-model concepts or create a health model brief and derived entity plan from the user's context. This skill does not author configuration or perform Azure writes.

## Required input

The skill benefits from the following input from the user:

- Architecture overview, high level system diagrams
- Operational concerns, such as reliability, performance, and availability requirements.
- User commitments and expectations for service levels.
- Any existing health model context or documentation.
- Observed issues, incidents, or gaps in telemetry that may affect health assessment.
- User and system flows, their dependencies, and shared source material.

## Explain concepts from provided context

Answer concept questions directly from the context the user already provided. Use plain, concrete language. Do not require an interview, brief, or another skill invocation for a concept-only answer.

When useful, anchor explanations to these meanings:

- **Entities** represent user flows, system flows, Azure resources or any other component required to build the health model.
- **Signals** provide health evidence.
- **Relationships and rollup** propagate dependency into entity health.
- **Healthy** means working as expected.
- **Degraded** means diminished function or performance.
- **Unhealthy** means not working or unacceptable performance.
- **Unknown** means insufficient evidence/signals.

Missing telemetry is a gap, not proof of health. Downtime accounting does not redefine these states.

## Define or refine health intent

For model planning or refinement, read [the brief template](templates/brief.md) for the output shape. Create or refine the brief and entity plan from conversation context or any user-provided file, including a high-level fenced Mermaid diagram in the brief. Use the user's requested form and location; the entity plan may be a section or a companion document. Existing accepted artifacts remain valid. Do not require a new filename or migration, or a new brief/diagram for concept-only answers or unrelated routine edits to accepted intent.

### Capture context and sources

Capture user concerns, priorities and commitments, user flows, system flows, dependencies and resources, proposed health meaning tied to user impact, assumptions, gaps and acceptance state. Record missing context as a gap rather than inventing it. Ask only for decisions that block intent quality.

Number every shared source `S1`, `S2`, and so on, with a descriptive label. Keep existing IDs stable: never renumber, reuse, or merge IDs merely because labels match. Append genuinely new material. If a cited source changes, retain the cited version and record the new version separately with its own ID and relationship to the earlier source.

For each source, retain its available original path, URL or conversation reference, available precise locator and revision/time, and a relevant excerpt or explicitly labeled summary. Preserve shared originals without deleting or overwriting them. Do not copy sensitive originals into the brief; exclude secrets and credentials and note redactions without reproducing them. Do not invent content, locations, message IDs, timestamps or access. Mark unavailable material as not read and retain only what is actually known; a link alone is not evidence of its contents. Never present a summary as a quotation.

Keep user-stated facts, source facts, directly observed results, and proposals/inferences distinct. For observations, include scope, observation window/time, actor identity and gaps when available. Consume supplied observations; when more are needed, identify the gap and the user's chosen read surface rather than starting Azure discovery.

### Separate ownership and model purpose

Assign separate models across distinct team, organizational-unit or legal ownership boundaries. Record each model's identity, purpose, owner/boundary, platform or workload role, root, scope and supporting sources. Multiple models per owner are allowed. Purpose, ownership and platform/workload roles are planning metadata, not Azure resource kinds or new schema properties. Unknown ownership or scope stays an explicit source-backed gap; do not invent an owner to complete a boundary.

A platform model owns shared platform health. For example, put shared AKS cluster health in the platform owner's model; workload models retain their workload-specific flows, signals and health meaning and reference the platform model instead of duplicating cluster-health ownership. The same Azure resource can still support distinct workload-specific entity roles with separate rationale and sources.

Record nesting as a local reference entity in the consuming model targeting another model resource. Its contribution is the referenced model's root state, rolled up through the consuming model's normal relationship, impact and dependency settings, as described in [nested health models](https://learn.microsoft.com/azure/azure-monitor/health-models/concepts#nested-health-models). Nesting is not ARM model-resource parentage, a generic group inside one model or a native relationship with endpoints in different models.

For each proposed reference, record the consuming entity, exact target model/resource ID and root, selected API/format contract, scope, required access and source IDs where known. Unknown targets, contracts, consent, permissions or observed health remain explicit gaps. Unresolved target, contract, scope or required-access checks leave affected links/operations unverified and non-executable; observed health is separate from intent acceptance and operation approval. Model boundaries and references grant no access across teams, organizational units, legal or tenant scopes. If self-reference or circular nesting is encountered, report a gap rather than propose it or assert undocumented service guarantees.

### Draw the high-level model

Show model/ownership boundaries, each root, key user/system flows or dependencies, and any nested-model references consistently with the entity plan. Reuse model/entity identifiers and attach supporting source IDs with available locators in the diagram or an adjacent mapping. Do not invent citations or imply that template owners/resources are user facts. Mark unsupported nodes, links and proposed rollup as pending.

Use quoted labels, `<br/>` for line breaks and theme-compatible defaults, not hardcoded light-only styling. Include a legend separating consumer-to-dependency arrows and model-resource references from health-state propagation in the reverse direction. Show actual configured rollup only when supported by configuration evidence; otherwise label it proposed or unknown. A diagram arrow is neither a native cross-model relationship nor evidence of access, evaluation or observed health. Keep diagram, boundary records and entity/source mappings aligned when refining the brief.

### Derive entities and resolve gaps

For every derived entity, record its identity, owning model, role, proposed health meaning, supporting source IDs and a short derivation explaining why it exists. References must resolve to the brief's register and precise source locations where available. Cover logical and resource-backed entities, nested-model reference entities and the implicit root when represented. Ground each root in its model purpose and available root contract, not fabricated telemetry. If one resource serves multiple entity roles, retain each role's rationale and sources separately.

Do not invent resources, thresholds, or SLOs. Missing, ambiguous, conflicting or unavailable evidence must remain visible beside the affected entity and in the gaps. Retain conflicting sources and alternative interpretations with their scope/time; do not silently choose one. Unsupported draft entities may state that no supporting source is available, but must remain pending rather than acquire fabricated citations.

Before accepting affected intent, resolve its evidence gaps or obtain explicit user confirmation of the concrete intent despite those gaps. Number that confirmation as a source with its available attribution/reference. It is not an observed measurement and does not close an unresolved observation gap.

### Review intent

Intent must be explicitly user-accepted before semantic configuration changes. Record what was accepted and its attributable user confirmation in the working artifact or current conversation. Acceptance covers model/ownership boundaries, purpose, concrete entity meaning, thresholds and relationship/rollup or nesting meaning where proposed. Scope consent, source recording, brief creation, a request to build, and implementation are not intent acceptance or Azure permission.

If new evidence or edits change accepted health meaning, mark the affected intent pending review until the user explicitly accepts the update. Evidence updates alone neither accept nor silently rewrite intent. Build or analyze may return new material using the same S-ID convention; they update a local brief only when the user requests it and never accept intent for the user.

Return the produced artifact path (if a file was requested) plus unresolved decisions. Stop before configuration authoring or cloud writes.
