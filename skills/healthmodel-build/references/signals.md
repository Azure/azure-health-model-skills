# Signal checks and model bindings

## Discovery evidence

Read this section before discovery or check recording. These are local evidence records, not native API properties or a second modelspec template.

Keep one Markdown evidence file per exact Azure resource type being evaluated. Use an established location first; otherwise use `signal-checks/<provider>/<resource-type-path>.md` relative to the designated modelspec. Retain the full canonical type, including nested type segments, and check that normalized paths cannot collide. Different instances of one type share a file, not a verification claim.

Record the telemetry source/workspace type and ID separately from the evaluated resource type. For a valid multi-type query, retain its actual shared scope and execution once, then link that result from every affected type file. Do not generalize it to unqueried resources. An unresolved resource type stays a classification gap in the census/modelspec; do not invent a type file or claim complete grouping.

Each check and run must retain:

- **Identity and scope:** stable check/run IDs and anchors; linked modelspec requirement/flow, entity and source IDs; evaluated type and exact resource IDs; intended source/workspace endpoint; tenant/subscription, read consent and caller identity. Record model identity/access evidence separately, with unavailable fields explicit.
- **Actual invocation:** intended measurement and exact resolved metric selection or query; parameters, units, window/instant, grain/step, dimensions and filters. Include the actual script, command or tool request inline, or an accessible versioned local script reference with revision/hash and invoked arguments. A proposed invocation is labeled unexecuted, never “used.”
- **Collected evidence:** actual numeric samples or returned observations, schema, row/series cardinality, coverage, warnings and errors sufficient to support the result. A verdict or script path without results is insufficient. Minimize unrelated data, exclude credentials and record redactions without exposing sensitive values.
- **Times and outcome:** original observation time/window and separate timezone-bearing collection time; definition existence, execution and numeric-verification outcomes; separate model-evaluation evidence; concrete unresolved reason and next check. Metadata-only, supplied, blocked and unexecuted evidence stays labeled, not promoted to live verification.
- **Version history:** preserve earlier cited runs and source S-IDs. Later runs, edited scripts, changed queries or bindings get new linked evidence and run-specific anchors; they cannot overwrite or inherit the verification of a different selection.

Link the files and specific check anchors from the modelspec's affected requirement/signal/entity/source and gap records using its existing fields and source links. Keep requirement-to-candidate-to-check/run links resolvable in both directions. Reconcile all census entries, including unresolved types and bindings, with verified and unresolved counts separately.

If a file cannot be saved, report that unsaved evidence and its reason. If the modelspec cannot be updated, distinguish successfully saved files from unsaved links. Do not claim persistence, create a replacement modelspec, or treat check completion as accepted intent, write approval or observed health.

## Check the API version

Identify the API version. Check its [signal definitions](https://learn.microsoft.com/rest/api/health-models/signal-definitions/get) and [entities](https://learn.microsoft.com/rest/api/health-models/entities/get) for fields and limits. Block unsupported or conflicting fields.

## Bind sources and access

- Bind one source per signal type per entity through `signalGroups` and `authenticationSetting`. Identify the effective principal.
- Model [access](https://learn.microsoft.com/azure/azure-monitor/health-models/create#permissions-required) requires Reader on represented resources and Monitoring Reader on queried workspaces. Access grants are not automatic.
- A successful user query proves neither that principal's access nor model evaluation.

## Define the signal

Include `signalKind`, definition and instance names, `signalDefinitionName` when reused, `displayName`, supported `refreshInterval`, `dataUnit`, measurement fields and `evaluationRules`.

- `dataUnit` labels values; it does not convert them.
- Test static rules below, at and above each boundary.
- `Dynamic` applies only to the unhealthy rule. Use only requirements supported by the selected schema.

## Name and update signals

- Use descriptive names of 3-260 alphanumeric or hyphen characters, with alphanumeric ends. Definition names must be unique within the model; instance names must be unique within the entity.
- Before editing a shared definition, list its consumers.
- For a rename, keep old and new names, binding changes, and affected group `members` references in the reviewed artifact.
- Report unresolved names. They count as Unknown and can be excluded.

## Verify evaluation

After refresh, use fresh `status.healthState`, `value`, `reportedAt` and `error` to verify evaluation. Provisioning success does not prove evaluation.
