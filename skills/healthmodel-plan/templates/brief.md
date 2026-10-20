# Health model brief: <purpose or model name>

Use this shape for planning or refinement in the user's chosen artifact. Keep existing accepted content and source IDs. Replace placeholders with supplied information or explicit gaps, not invented values.

## Purpose and scope

- Goals, priority outcomes and scope: <user intent and supporting S-IDs>
- Existing model or intent artifacts: <available references, or not supplied>

## Models and ownership boundaries

Keep distinct team, organizational-unit and legal ownership boundaries in separate models; multiple models may have the same owner. Purpose and platform/workload role are planning metadata, not Azure resource kinds or schema properties. Unknown owners or scopes remain gaps, not guessed assignments.

| Model identity | Purpose and platform/workload role | Owner and team/organizational/legal boundary | Tenant, subscription and resource scope | Root entity identity | Sources or gap |
|----------------|------------------------------------|---------------------------------------------|-----------------------------------------|----------------------|----------------|
| <stable plan ID; exact model resource ID if known> | <purpose and role, or gap> | <source-backed owner/boundary, or unknown> | <known scope and consent, or gap> | <implicit root identity, or gap> | <S-IDs with locators, or missing evidence> |

Shared AKS cluster health belongs to the platform owner's model. Workloads reference that model and retain workload-specific health/flows; do not duplicate shared cluster-health ownership. Preserve distinct workload-specific roles backed by the same Azure resource.

## Nested-model references

| Consuming model and local reference entity | Target model resource ID and root | Intended dependency and root-state rollup | Selected API/format and required access | Sources, gaps and acceptance |
|-------------------------------------------|-----------------------------------|-------------------------------------------|----------------------------------------|------------------------------|
| <model/entity plan IDs> | <exact ID and root, or unknown> | <purpose, relationship/impact/dependencies, proposed or configured> | <verified contract, caller/model access and scope consent, or unknown> | <S-IDs, unresolved checks and pending/accepted intent reference> |

Nesting references another model resource through a local entity; its state contribution is that model's root health. Native relationship endpoints stay within the consuming model. This is not ARM model-resource parentage or a generic grouping substitute. A reference grants no cross-team, organizational, legal or tenant access. Unknown target IDs, contracts, consent, access or observed health remain explicit gaps. Unresolved target, contract, scope or required-access checks leave affected links/operations unverified and non-executable; observed health is separate from intent acceptance and operation approval. Flag self/circular nesting as a gap rather than assume service guarantees.

## High-level health model diagram

Edit this small diagram to match the boundary and entity plan. Every `M_*` and `E_*` identifier below is a placeholder, not a discovered model, owner or resource. Replace labels and `S-IDs pending` with source-backed identities/citations or explicit gaps; map every retained node to an entity-plan row and every model boundary to the table above. Remove inapplicable sample nodes/links. All sample arrows are proposals, not observed health or accepted configuration.

```mermaid
flowchart LR
    subgraph M_WORKLOAD["M_WORKLOAD: proposed workload owner/model"]
        E_WR["E_WR: workload root<br/>sources: S-IDs pending"]
        E_FLOW["E_FLOW: key workload flow<br/>sources: S-IDs pending"]
        E_REF["E_REF: local platform reference<br/>target ID/access: unknown<br/>sources: S-IDs pending"]
        E_WR -->|"depends on (proposed)"| E_FLOW
        E_FLOW -->|"depends on (proposed)"| E_REF
        E_FLOW -.->|"health rollup (proposed)"| E_WR
        E_REF -.->|"health rollup (proposed)"| E_FLOW
    end
    subgraph M_PLATFORM["M_PLATFORM: proposed platform owner/model"]
        E_PR["E_PR: platform root<br/>sources: S-IDs pending"]
        E_SHARED["E_SHARED: shared platform health<br/>sources: S-IDs pending"]
        E_PR -->|"depends on (proposed)"| E_SHARED
        E_SHARED -.->|"health rollup (proposed)"| E_PR
    end
    E_REF ==>|"model-resource reference (proposed)"| E_PR
    E_PR -.->|"referenced root state (proposed)"| E_REF
```

Legend: solid arrows point from consumer to dependency, not in the direction of health propagation. Thick arrows bind a model-resource reference, not a native cross-model relationship. Dotted arrows show the opposite health-state contribution/rollup direction, subject to the selected contract, impact/dependency settings, access and evaluation. Replace `proposed` with `configured` only when cited configuration supports it; neither means observed health. Use quoted labels, `<br/>` line breaks and theme defaults without light-only styles.

## User concerns and commitments

| Concern or priority | User impact and service expectations | Sources or gap |
|---------------------|--------------------------------------|----------------|
| <concern> | <impact and supplied commitment, or unknown> | <S-IDs or missing evidence> |

## User flows

| Flow | User outcome and steps | Dependencies and resources | Sources or gap |
|------|------------------------|----------------------------|----------------|
| <flow> | <supplied outcome and steps, or gap> | <known dependencies, or gap> | <S-IDs or missing evidence> |

## System flows

| Flow | System interactions | Dependencies and resources | Sources or gap |
|------|---------------------|----------------------------|----------------|
| <flow> | <supplied interactions, or gap> | <known dependencies, or gap> | <S-IDs or missing evidence> |

## Shared source material

Repeat the following entry for every shared source, including user confirmations. Start at S1 for a new register and append unused numbers without renumbering or reusing existing IDs. Distinct sources with the same label keep distinct IDs. Preserve cited versions and shared originals; record a changed version under a new ID linked to its predecessor.

### <S-number>: <descriptive label>

- Evidence class: <user-stated fact, source fact, observed result, proposal/inference, or user confirmation>
- Original location/reference: <supplied path, URL or conversation reference; explicitly unavailable if absent>
- Precise locator and revision/time: <available section, page, line, message or time reference; identify anything unavailable>
- Content: <relevant excerpt explicitly marked as a quote, or explicitly labeled summary; mark unavailable material not read and include no invented contents>
- Scope and limitations: <relevance, uncertainty or conflict; for observations include available scope, window/time, actor identity and execution status>
- Related source/version: <S-ID and relationship, if applicable>
- Redactions: <note excluded sensitive content without copying it, or none>

Source recording establishes provenance, not truth, intent acceptance, query execution or Azure permission. A user confirmation is not a measurement. Keep summaries separate from quotations and never copy secrets or credentials.

## Derived entity plan

Include every logical or resource-backed entity, local nested-model reference and implicit root when represented. Keep each role distinct when one resource supports several entities. Use the same model/entity IDs as the diagram. Source IDs must resolve to the register above; add precise source locators where available. Unsupported draft rows explicitly say no supporting source is available and remain pending.

| Model and entity identity/role | Flows, resources and dependencies | Proposed health meaning and user impact | Supporting sources and short derivation | Evidence gaps or conflicts | Intent acceptance |
|-------------------------------|-----------------------------------|-----------------------------------------|-----------------------------------------|----------------------------|-------------------|
| <model ID; entity/diagram ID; logical, resource-backed, root or nested reference role> | <role; known resource/target identity if relevant; same-model relationships and rollup meaning> | <healthy, degraded, unhealthy and unknown meaning; supplied thresholds or open decisions> | <S-IDs with available locators; why this entity and role follow, or no supporting source available> | <gap references, alternatives, or none> | <pending, or explicitly accepted with reference below> |

## Gaps and open decisions

| Gap or conflict | Affected intent/entities | Known evidence and alternatives | Required resolution or explicit user confirmation | State |
|-----------------|--------------------------|--------------------------------|--------------------------------------------------|-------|
| <missing, ambiguous, conflicting or unavailable evidence> | <affected scope> | <S-IDs, known scope/time and competing interpretations, or no evidence> | <what must be resolved or confirmed before intent acceptance> | <open, resolved with evidence, or intent confirmed while observation gap remains> |

Do not accept affected intent until evidence is resolved or the user explicitly confirms the concrete intent despite the gap. Record that confirmation as an S-ID; retain any unresolved observation gap without claiming measurement.

## Intent acceptance

| Concrete intent and affected models/entities | State | Attributable user acceptance/reference |
|---------------------------------------------|-------|----------------------------------------|
| <model purpose/ownership boundaries, entity meaning, thresholds, nesting and relationships/rollup where proposed> | <pending or explicitly accepted> | <available user confirmation reference and S-ID; no inferred acceptance> |

Accept only the concrete intent the user reviewed. Changed meaning returns affected intent to pending. Source recording, scope consent, brief creation, implementation and a request to build do not accept intent or authorize Azure operations. Existing accepted intent may reference its original artifact or conversation without migration.
