# Resources and relationships

## Sources and scope

- Use scoped inventory, resource properties and model configuration.
- Prefer documented native reads in `az monitor health-models` (preview extension) when they match the needed read.
- If matching native read coverage is unavailable, use documented `az rest` read fallback with explicit operation and API version. Do not invent subcommands.
- Azure Resource Graph can locate resources. It does not establish runtime reachability or complete dependencies.
- Identify resources by full resource ID and model entities by entity ID/name.
- One resource can back several independently evaluated entities. Keep those entities separate.
- Resources may cross subscriptions within the tenant. Clarify scope before following references beyond the requested scope.
- Use existing available tools and authentication only. Do not auto-install extensions, repair access, or initiate login.

## Existing alert rules

For a requested lookup, start from supplied rule material and the user's health objective, confirmed placement and target model/entity/flow IDs. Missing objective or placement choices are user-input gaps; missing rule evidence is research/lookup. If suitability depends on an unresolved choice, return candidates and the question, not a chosen association.

Agree tenant, subscription, resource scope, relevant rule kinds and filters before additional reads. Use only already available authorized interfaces: supplied accessible inventory, documented Azure Monitor alert-rule list/get operations for the relevant rule kinds, or Azure Resource Graph within that scope. Resolve the documented surface and API version supported by the available tool; do not invent health-model CLI rule subcommands. Resource Graph results are candidates, not proof of complete alert-rule coverage or suitability. Read the relevant native rule configuration when required to verify a match, without broad-scanning or crossing unapproved boundaries.

Return full rule resource IDs and only suitability-relevant facts: target scope, conditions/health meaning and current enabled/configuration state where available. Relate these to the supplied objective and confirmed placement; check the selected contract before claiming the rule can be associated there. Do not infer notification routing or select action groups/recipients. Include source S-IDs, caller identity, examined scope/rule kinds/filters, collection time, source time if available, pagination and coverage limits.

- Verified suitable match: report the exact full rule ID and supporting match evidence. A match is not proof of evaluated health or permission to associate it.
- Complete lookup with no suitable rule: state the examined scope and evidence of complete coverage, and tell the user to create a suitable alert rule before association can be completed. This includes a complete empty inventory; it is not a global absence claim.
- Unavailable, denied, failed, throttled, truncated or partial lookup: keep a `research/lookup` gap and `problem: <concrete reason>`, not a creation requirement or verified absence. Report the missing read surface/coverage; access or consent the user must supply is a separate `user input` gap. Never install tools, initiate login, repair access or grant permissions.
- Multiple plausible matches: retain candidate IDs and distinguishing evidence. Resolve factual uncertainty through scoped reads where possible; user preference/selection remains `user input`. Do not choose arbitrarily.

When a modelspec is designated, return these outcomes to its existing alert/gap rows and source register, preserving stable IDs and separate intent acceptance. Otherwise answer directly without creating a modelspec. This branch is read-only lookup, not rule authoring, association, deployment or routing changes.

## Relationships

- Models have one root.
- Distinguish dependency relationships from aggregation relationships.
- Label each edge's source: configured connection, declared model relationship, observed traffic, user statement or inference.
- A configured endpoint does not prove reachability. Missing edges do not prove independence.

## Discovery ownership

- Preserve discovery ownership alongside manual entities.
- Discovery runs every five minutes.
- Overlapping manual/discovered entities can duplicate resources.
- Discovered entities cannot be manually deleted.
- Report ownership or freshness gaps. Do not propose repairs.
