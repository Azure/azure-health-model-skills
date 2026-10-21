---
name: healthmodel-plan
description: "Explain Azure Monitor health-model concepts, or turn architecture, user concerns, user and system flows, ownership boundaries and shared material into a brief with a high-level Mermaid diagram and source-backed platform/workload entity plan."
---

# Health model plan

## Goal
Explain health-model concepts or create a health model brief and derived entity plan from the user's context. This skill will gather information and guide the user on how to do health modelling. 

## Required input

The skill benefits from the following input from the user:

- Architecture overview, high level system diagrams
- Operational concerns, such as reliability, performance, and availability requirements.
- User commitments and expectations for service levels.
- Any existing health model context or documentation.
- Observed issues, incidents, or gaps in telemetry that may affect health assessment.
- User and system flows, the health objective for each flow, their dependencies, and shared source material.
- Where the user wants alerts placed, relevant existing alert-rule references/inventory, and any notification-routing choices.

## Explain concepts from provided context

Answer concept questions directly from the context the user already provided. Use plain, concrete language. Do not require an interview, brief, or another skill invocation for a concept-only answer.

This are the important health modelling terms that we want to introduce to the user:

- **Entities** represent user flows, system flows, Azure resources or any other component required to build the health model. Alerts are on the entities, but also you can configure the health rollup. Entities have their own health state and health history and external health reports are sent to entities. Deleting an entity also make you lose it's history. Each health model comes with a root entity that has the same name as the health model.
- **Signals** provide health evidence. They can be based on Log Analytics Queries, Azure Monitor metrics or Azure Monitor Workspace PromQL queries. If a signal is deleted, you'll lose it's health history. There are also signal aggregation groups, that allow multiple signals to have a custom rollup.
- **Relationships** propagate dependency into entity health. At the top level, the entities should have a relationship to the health model root entity.
- **Signal Definition** signals can be saved as resuable definitions, which is the recommended way to manage them. Their thershold can be overridden on the entity level.
- **Health objectives** how much percentage of time an entity is expected to be healthy.
- **Health States** define the condition of an entity based on its signals and relationships.
  - **Healthy** means working as expected.
  - **Degraded** means diminished function or performance.
  - **Unhealthy** means not working or unacceptable performance.
  - **Unknown** means insufficient evidence/signals.


## What does health mean for the workload or situation?

For model planning or refinement, read [the brief template](templates/brief.md) for the output shape and shared progress/source contract. Create or refine the brief and entity plan from conversation context or any user-provided file, including a high-level fenced Mermaid diagram in the brief. Use the user's requested form and location; the entity plan may be a section or an existing companion document linked from the brief, not a competing status document. Existing accepted artifacts remain valid. Refine only relevant sections of a designated working brief; do not require a new filename, migration, or retrospective timestamp completion. Concept-only answers and unrelated routine edits to accepted intent need no new brief/diagram.

### Capture context and sources

Capture user concerns, priorities and commitments, user flows, system flows, dependencies and resources, proposed health meaning tied to user impact, assumptions, gaps and acceptance state. Ask for the health objective of each user flow and each system flow. Retain the supplied qualitative goal or numeric target/window without inventing an SLO, substituting resource health, or assuming a native health-objective configuration. Record absent or conflicting goals as user-input gaps. Ask only for decisions that block intent quality.

Number every shared source `S1`, `S2`, and so on, with a descriptive label. Keep existing IDs stable: never renumber, reuse, or merge IDs merely because labels match. Append genuinely new material. If a cited source changes, retain the cited version and record the new version separately with its own ID and relationship to the earlier source.

For each source, retain its available original path, URL or conversation reference, precise locator/version and actual referenced/collected-at time. Keep source creation/event/version time separate and explicitly unavailable if unknown. Follow the template's timezone and recorded-at rules; a current clock cannot recover an earlier message or decision time. Record each material user input and decision with its attribution, S-ID, actual available input/decision time and separate capture time, including intent confirmations.

An accessible path/file/URL with locator and version can replace copied contents. Check accessibility and read relevant material before relying on it; a link alone is not evidence of its contents. Full Azure resource IDs are sufficient identity; keep decision-relevant facts, derivations, scope and consent without exhaustive property dumps. Preserve shared originals and cited versions. Do not copy sensitive originals into the brief; exclude secrets and credentials and note redactions without reproducing them. Do not invent content, locations, message IDs, timestamps or access. Mark unavailable material as not read and retain only what is actually known. Never present a summary as a quotation.

Keep user-stated facts, source facts, directly observed results, and proposals/inferences distinct. For observations, include scope, observation window/time, actor identity and gaps when available. Consume supplied observations; when more are needed, identify the gap and the user's chosen read surface rather than starting Azure discovery.

### Separate ownership and model purpose

Assign separate models across distinct team, organizational-unit or legal ownership boundaries. Record each model's identity, purpose, owner/boundary, platform or workload role, root, scope and supporting sources. Multiple models per owner are allowed. Purpose, ownership and platform/workload roles are planning metadata, not Azure resource kinds or new schema properties. Unknown ownership or scope stays an explicit source-backed gap; do not invent an owner to complete a boundary.

A platform model owns shared platform health. For example, put shared AKS cluster health in the platform owner's model; workload models retain their workload-specific flows, signals and health meaning and reference the platform model instead of duplicating cluster-health ownership. The same Azure resource can still support distinct workload-specific entity roles with separate rationale and sources.

Record nesting as a local reference entity in the consuming model targeting another model resource. Its contribution is the referenced model's root state, rolled up through the consuming model's normal relationship, impact and dependency settings, as described in [nested health models](https://learn.microsoft.com/azure/azure-monitor/health-models/concepts#nested-health-models). Nesting is not ARM model-resource parentage, a generic group inside one model or a native relationship with endpoints in different models.

For each proposed reference, record the consuming entity, exact target model/resource ID and root, selected API/format contract, scope, required access and source IDs where known. Unknown targets, contracts, consent, permissions or observed health remain explicit gaps. Unresolved target, contract, scope or required-access checks leave affected links/operations unverified and non-executable; observed health is separate from intent acceptance and operation approval. Model boundaries and references grant no access across teams, organizational units, legal or tenant scopes. If self-reference or circular nesting is encountered, report a gap rather than propose it or assert undocumented service guarantees.

### Draw the high-level model

Show model/ownership boundaries, each root, key user/system flows or dependencies, and any nested-model references consistently with the entity plan. Reuse model/entity identifiers and attach supporting source IDs with available locators in the diagram or an adjacent mapping. Do not invent citations or imply that template owners/resources are user facts. Mark unsupported nodes, links and proposed rollup as pending.

Use a top-to-bottom Mermaid `flowchart TB` (equivalently `TD`), including when refining a designated brief; do not override subgraphs with horizontal or bottom-up directions. Use quoted labels, `<br/>` for line breaks and theme-compatible defaults, not hardcoded light-only styling. Include a legend separating consumer-to-dependency arrows and model-resource references from health-state propagation in the reverse direction. Show actual configured rollup only when supported by configuration evidence; otherwise label it proposed or unknown. A diagram arrow is neither a native cross-model relationship nor evidence of access, evaluation or observed health. Keep diagram, boundary records and entity/source mappings aligned when refining the brief.

### Derive entities and resolve gaps

For every derived entity, record its identity, owning model, role, proposed health meaning, supporting source IDs and a short derivation explaining why it exists. References must resolve to the brief's register and precise source locations where available. Cover logical and resource-backed entities, nested-model reference entities and the implicit root when represented. Ground each root in its model purpose and available root contract, not fabricated telemetry. If one resource serves multiple entity roles, retain each role's rationale and sources separately.

Do not invent resources, thresholds, or SLOs. Missing, ambiguous, conflicting or unavailable evidence must remain visible beside the affected entity and in the gaps. Retain conflicting sources and alternative interpretations with their scope/time; do not silently choose one. Unsupported draft entities may state that no supporting source is available, but must remain pending rather than acquire fabricated citations.

Classify each gap as `research/lookup` for discoverable facts or `user input` for commitments, placement/preferences or user-supplied access/consent. Link affected rows and identify the next check/choice and responsible skill or user. Split mixed gaps: a lookup may establish rule inventory but cannot select a user's health commitment or grant access.

Before accepting affected intent, resolve its evidence gaps or obtain explicit user confirmation of the concrete intent despite those gaps. Number that confirmation as a source with its available attribution/reference. It is not an observed measurement and does not close an unresolved observation gap.

### Place alerts and find existing rules

Ask the user where each alert should be placed, recording the confirmed model/entity/flow IDs, health objective and attributable, dated confirmation in the brief. If placement could mean notification destinations/routing, clarify it; do not choose action groups, recipients or routing.

Read supplied rule references/inventory first and retain full rule resource IDs, relevant conditions/scope and suitability evidence. Missing inventory is a research/lookup gap. When additional retrieval is requested and authorized, use [analyze's scoped existing-rule lookup](../healthmodel-analyze/references/discovery.md#existing-alert-rules) through already available documented read surfaces. Supply the designated brief path, agreed tenant/subscription/resource scope, target IDs and objective/placement evidence. Do not start broad Azure discovery or require another installed skill; unavailable retrieval stays a reported gap.

Return lookup scope, filters, collection time, coverage and supporting S-IDs to the alert row. Reuse only a verified suitable rule; ambiguous candidates need distinguishing evidence or a user selection recorded as user input. Only a complete lookup with no suitable rule warrants telling the user to create a suitable alert rule before association can be completed. Unavailable, denied or partial lookup remains a research problem, not verified absence. Rule creation/association and native configuration are outside planning; no match or placement decision authorizes writes.

### Review intent

Intent must be explicitly user-accepted before semantic configuration changes. Record what was accepted and its attributable user confirmation in the working artifact or current conversation. Acceptance covers model/ownership boundaries, purpose, concrete entity meaning, thresholds and relationship/rollup or nesting meaning where proposed. Scope consent, source recording, brief creation, a request to build, and implementation are not intent acceptance or Azure permission.

If new evidence or edits change accepted health meaning, mark the affected intent pending review until the user explicitly accepts the update. Evidence updates alone neither accept nor silently rewrite intent. Build and analyze return task-relevant progress, blockers and evidence to the same designated brief using its stable S-IDs and [shared progress contract](templates/brief.md#shared-progress). Initialize tracked rows as `new`, use `done` only with scoped completion evidence, and use `problem: <concrete reason>` for blocked/failed work. Include Status in every item table while keeping intent acceptance, observed health and operation approval separate. Preserve unrelated rows, original sources and model/entity identities. If the brief is unavailable or unwritable, report the unsaved update and reason without creating a replacement or claiming persistence. A standalone answer without a designated brief needs no file.

Return the produced artifact path (if a file was requested) plus unresolved decisions. Stop before configuration authoring or cloud writes.
