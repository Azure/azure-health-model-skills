# Health model modelspec: helloagents

Status: draft for review. Model boundaries, health meaning, thresholds and rollup are not accepted. No configuration or Azure writes are authorized by this modelspec.

## Purpose and scope

- Priorities: AI inference latency and application availability across regions (S1).
- Proposed outcome: observe whether users can obtain usable agent responses, how quickly responses arrive, and whether regional redundancy remains available (S10).
- Tenant: `46693104-8c42-47b7-98e3-985ed39402f6`.
- Subscription: `ME-MngEnvMCAP340513-anbossar-1`, `6fc552c5-06b6-43d7-ac70-2f1eda1be033`. The user confirmed read-only discovery in this subscription (S2).
- Discovery scope: 12 resource groups whose names contain `alwayson`, including managed groups. Observations were collected in this conversation on 2026-10-20; exact collection times are unavailable. This modelspec does not refresh those reads.
- Intended serving scope: Sweden Central and East US 2. Germany West Central has a disabled Front Door origin and is proposed for exclusion from expected capacity until its intended role is confirmed (S4, S10).
- Existing artifacts: `helloagents-health` dashboard resource exists, but its contents were not returned. No existing health model configuration, evaluated health or retained history was inspected (S9).
- Coverage is incomplete: the generic inventory omitted resources returned by service-specific reads. Resource presence, provisioning success and ready replicas do not establish measured user availability (S3-S9).

## Models and ownership boundaries

| Model identity | Purpose and role | Owner and boundary | Resource scope | Root identity | Sources or gap |
|---|---|---|---|---|---|
| `M_HELLOAGENTS` (proposed name `helloagents`; ARM ID not assigned) | Workload model for usable agent responses, inference latency and regional resilience | Team, organizational and legal ownership unknown | Confirmed subscription; helloagents routing, regional workload paths and application-specific AI/data dependencies below | `E_ROOT`, logical root role; service-created root contract not verified | S1, S4-S8, S10; G1, G9 |

Shared AKS infrastructure should belong to its platform owner's model if a distinct ownership boundary exists. This draft includes workload readiness on AKS, not ownership of shared cluster health. Shared AI and data ownership also need confirmation. Separate ownership requires separate models and reviewed references rather than assumed access.

## Nested-model references

No nested reference is selected. No exact platform, AI or data health model ID, root, API contract or model-identity access was observed. Potential references remain non-executable pending G1 and G9. A future local reference entity would contribute the target model's root state through reviewed local rollup settings; it would not create a cross-model native relationship or grant access.

## High-level health model diagram

```mermaid
flowchart TD
    subgraph M_HELLOAGENTS["M_HELLOAGENTS: workload model<br/>Owner unknown; draft"]
        E_ROOT["E_ROOT: agent experience"]
        E_AVAIL["E_AVAIL: availability"]
        E_LATENCY["E_LATENCY: inference performance"]
        E_EDGE["E_EDGE: Front Door routing"]
        E_REGIONS["E_REGIONS: regional serving capacity"]
        E_SE["E_SE: Sweden application path"]
        E_US["E_US: East US application path"]
        E_AI["E_AI: application-used model deployments"]
        E_DATA["E_DATA: shared grain storage"]
        E_CLUSTER_US["E_CLUSTER_US: East US clustering"]
        E_ROOT --> E_AVAIL
        E_ROOT --> E_LATENCY
        E_AVAIL --> E_EDGE
        E_AVAIL --> E_REGIONS
        E_REGIONS --> E_SE
        E_REGIONS --> E_US
        E_AVAIL --> E_AI
        E_AVAIL --> E_DATA
        E_US --> E_CLUSTER_US
        E_LATENCY --> E_AI
    end
```

Legend: solid arrows mean proposed consumer-to-dependency relationships. Health contributions would flow in reverse, subject to reviewed impact and aggregation settings. No configured rollup or observed health is shown. There are no model-resource references in this diagram. Node sources and derivations appear in the entity plan.

`E_REGIONS` represents alternative serving paths, not a requirement that both regions succeed for every request. Losing one region should expose diminished redundancy without automatically declaring a global outage. Shared AI or storage failures can affect both paths. Exact aggregation, signal placement and precedence remain open (G3, G9).

## User concerns and commitments

| Concern | User impact and expectation | Source or gap |
|---|---|---|
| AI inference latency | Responses should begin and complete within acceptable times; distinguish first-token delay from generation time | S1; numeric objectives, percentile windows and streaming expectations missing (G2) |
| Multi-region availability | Application should remain usable despite a regional failure | S1; availability target, failover tolerance and minimum required regional capacity missing (G3) |

Proposed state meanings (S10): Healthy means usable responses within agreed objectives and intended regional capacity available. Degraded means service remains usable with diminished performance or redundancy. Unhealthy means service fails or performance becomes unacceptable. Unknown means evidence is missing, stale or insufficient. Degraded does not count as downtime; downtime accounting and evaluation windows still need agreement.

## User flows

| Flow | Outcome and steps | Dependencies | Sources or gap |
|---|---|---|---|
| `F_AGENT` (proposed) | User reaches the web/API endpoint, submits an agent request and receives a usable response | Front Door, regional API/web path, AI deployment, application state storage | S4-S7 support components; exact request, authentication and response validation are unverified (G4) |
| `F_CONTINUITY` (proposed) | Agent requests remain usable when one serving region is unavailable | Front Door origin selection, surviving regional workload and shared dependencies | S4 supports two enabled equal-priority origins; no failover test or session-continuity evidence (G3, G4) |

## System flows

| Flow | Observed configuration or proposed interaction | Resources | Sources or gap |
|---|---|---|---|
| Edge routing | Enabled `route-helloagents`, pattern `/*`, forwards HTTP to `og-helloagents-default`; Sweden and East US origins enabled with priority 1 and weight 1000; Germany origin disabled | `fd-alwaysonn`, `ep-helloagents` | S4; settings do not prove traffic distribution or failover |
| Origin probing | HTTP HEAD `/health` every 30 seconds; sample size 4, successful samples required 3; session affinity enabled | Helloagents origin group | S4; handler dependency coverage unverified |
| East US inference | API endpoint setting targets the shared AI account; default deployment `gpt-41-mini`; configured choices `gpt-41`, `gpt-41-mini`, `gpt-41-nano`, `gpt-54`, `gpt-54-mini` | `helloagents` deployment and `ai-svc-alwaysonn-fiqhqx` | S5, S6; configured choices do not establish actual usage or latency |
| East US state | Clustering endpoint targets regional Cosmos; grain storage endpoint targets shared Cosmos in Sweden | `cosmos-orl-alwaysonn-eastus2-001`, `cosmos-alwaysonn-fiqhqx` | S5, S7; runtime success and Sweden bindings unverified |
| Telemetry | API declares Application Insights and OpenTelemetry settings with `cloud.region=eastus2` and `stamp=001`; App Insights uses the global Log Analytics workspace | `ai-alwaysonn`, `law-alwaysonn-global` | S5, S8; ingestion, sampling effects and span coverage unverified |

## Shared source material

Sources below summarize results already returned in this conversation. Source IDs are introduced here; earlier messages did not assign IDs. No secrets, keys, connection-string credentials or personal identity names are retained. Observation windows are point-in-time configuration reads on 2026-10-20, not telemetry measurement intervals. The Azure caller type was `user`; its exact identity and the Kubernetes caller identity are unavailable. Model-identity access was not tested.

### S1: User health concerns

- Class and location: user-stated facts; initial request in this conversation, 2026-10-20; message ID unavailable.
- Summary: inspect alwayson resource groups and suggest a health model for helloagents, prioritizing AI inference latency and multi-region availability.
- Limits: no numeric SLOs, ownership or accepted health-state thresholds supplied.

### S2: Subscription scope confirmation

- Class and location: observed `az account show` result and user response to the Azure Scope question in this conversation, 2026-10-20.
- Summary: account result identified the tenant/subscription above and caller type `user`. User selected "Yes, inspect this subscription".
- Limits: consent covers discovery, not semantic model acceptance, deployment or permission grants.

### S3: Resource group and generic resource inventories

- Class and location: observed `az group list` and `az resource list` results in this conversation, 2026-10-20.
- Summary: 12 matching groups and 214 generic inventory records. Types included AKS, AI Services, Cosmos DB, storage, networking, monitoring, identities, Event Hubs, registry, Key Vault and machine-learning workspaces.
- Limits: generic inventory omitted East US AKS, regional Cosmos accounts and Front Door later returned by specialized lists. Germany's stamp resource-group list returned empty despite a Cosmos-specific result naming a resource there. These conflicts remain unresolved; no complete inventory claim is made.

### S4: Front Door helloagents route and origins

- Class and location: observed `az afd profile list`, `endpoint list`, `route list`, `origin-group list` and `origin list` results in this conversation, 2026-10-20.
- Summary: Standard Front Door profile, enabled helloagents endpoint/route, two enabled equal-priority origins, disabled Germany origin and probe/session settings described above.
- Resource: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-global/providers/Microsoft.Cdn/profiles/fd-alwaysonn`.
- Endpoint: `ep-helloagents-c6hkf6apdyaveqd2.b02.azurefd.net`.
- Limits: configuration only; no observed origin probe results, request success or failover measurements.

### S5: AKS configuration and East US workload

- Class and location: observed `az aks list/show`, `kubectl config current-context`, workload listings and selected helloagents deployment fields in this conversation, 2026-10-20.
- Summary: two clusters, each reporting one system node and no configured zones. East US API/web deployments each reported 2/2 ready replicas; API readiness/liveness paths were `/health`. Environment fields establish the AI/data bindings and telemetry labels above.
- Sweden cluster: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-swedencentral-001/providers/Microsoft.ContainerService/managedClusters/aks-alwaysonn-swedencentral-001`.
- East US cluster: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-eastus2-001/providers/Microsoft.ContainerService/managedClusters/aks-alwaysonn-eastus2-001`.
- Limits: Kubernetes context selection was blocked by the tool; only the current East US context was inspected. Replicas are not independent-node redundancy or end-to-end health evidence.

### S6: AI account and deployments

- Class and location: observed `az cognitiveservices account show` and `deployment list` results in this conversation, 2026-10-20.
- Resource: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-global/providers/Microsoft.CognitiveServices/accounts/ai-svc-alwaysonn-fiqhqx`.
- Summary: AIServices account located in Sweden Central, public network access disabled. Six GlobalStandard deployments returned: the five configured application choices plus `gpt-6-luna`.
- Limits: exclude `gpt-6-luna` from application-used deployment entities unless usage is established. Account location and GlobalStandard SKU do not establish inference execution location, application failover or latency.

### S7: Cosmos and storage configuration

- Class and location: observed `az cosmosdb list` and `az storage account list` results in this conversation, 2026-10-20.
- Shared grain storage: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-global/providers/Microsoft.DocumentDB/databaseAccounts/cosmos-alwaysonn-fiqhqx`.
- East US clustering: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-eastus2-001/providers/Microsoft.DocumentDB/databaseAccounts/cosmos-orl-alwaysonn-eastus2-001`.
- Summary: shared Cosmos has one Sweden region and automatic failover disabled. Regional Cosmos accounts returned for Sweden, East US and Germany each have one location, no zone redundancy and automatic failover enabled. Listed storage accounts use Standard_LRS.
- Limits: an automatic-failover flag with one configured Cosmos location does not demonstrate regional redundancy. Storage presence does not establish a helloagents dependency. Conflicts with S3 remain open.

### S8: Available metrics and monitoring configuration

- Class and location: observed AI `az monitor metrics list-definitions`, `diagnostic-settings list`, App Insights resource read and AKS monitoring configuration in this conversation, 2026-10-20.
- Summary: AI definitions include `TimeToResponse`, `TimeToLastByte`, `NormalizedTimeBetweenTokens`, `ModelRequests` and `ModelAvailabilityRate`. Latency definitions report milliseconds and primary Average aggregation. Request dimensions include status code, deployment, region and stream type.
- App Insights resource: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-global/providers/Microsoft.Insights/components/ai-alwaysonn`.
- Summary: App Insights references `law-alwaysonn-global`; AKS metrics monitoring is enabled. AI diagnostic settings send enabled logs/metrics to a governance workspace outside the requested groups.
- Limits: governance workspace contents were not queried. Metric definitions prove availability of a metric contract, not samples, application attribution or p95 latency. No telemetry query or synthetic inference request was executed.

### S9: Existing dashboard read

- Class and location: observed `az resource show` result for `helloagents-health` in this conversation, 2026-10-20.
- Resource: `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-alwaysonn-global/providers/Microsoft.Dashboard/dashboards/helloagents-health`.
- Summary: resource exists and returned provisioningState Succeeded; dashboard tiles/queries were not returned.
- Limits: this is not a verified health-model resource or evidence of monitoring coverage.

### S10: Proposed health intent

- Class and location: assistant proposal in the preceding answer and this modelspec, 2026-10-20.
- Summary: organize helloagents around successful agent requests, inference performance, regional serving capacity and shared dependencies. Use end-to-end and region-targeted checks, with separate latency and redundancy states.
- Limits: proposals are not observations or accepted commitments. The user's request to create this file authorizes documentation only.

## Derived entity plan

All entities belong to proposed `M_HELLOAGENTS`. Every row is pending review. State meanings above apply; missing or stale evidence yields Unknown. Exact thresholds and rollup remain unresolved.

| Identity and role | Flow, resources and dependencies | Proposed health meaning | Sources and derivation | Gaps |
|---|---|---|---|---|
| `E_ROOT`, root | `F_AGENT`, `F_CONTINUITY`; availability and inference branches | Usable responses within accepted objectives; no independent root measurement is asserted | S1, S10: represents the user's two concerns together | G1-G4, G9 |
| `E_AVAIL`, logical flow | Edge, regional serving capacity, AI and shared grain storage | Healthy when requests succeed; Degraded for diminished usable service; Unhealthy for unavailable service | S1, S4-S7, S10: dependency failures can prevent agent responses | G3, G4, G7, G9 |
| `E_LATENCY`, logical flow | Application-observed inference timing, split by caller region, model and streaming mode | Compare first-token and completion latency against accepted degraded/unhealthy limits | S1, S5, S6, S8, S10: separate application delay from provider averages | G2, G4, G6 |
| `E_EDGE`, resource-backed role | Helloagents route/origin group in `fd-alwaysonn` | User path reaches an eligible origin; correlate edge failures with synthetic success | S4: observed ingress and routing configuration | G3, G4, G6 |
| `E_REGIONS`, logical resilience role | Sweden and East US paths as alternatives | Both intended paths available: Healthy; one lost while users remain served: Degraded; none usable: Unhealthy | S4, S5, S10: preserve redundancy information without requiring both regions for each request | G3, G5, G9 |
| `E_SE`, workload path | Sweden Front Door origin and helloagents workload on Sweden AKS | Region-targeted usable agent requests and workload readiness | S4, S5: enabled origin and cluster exist, but workload readiness is unverified | G4, G5, G7 |
| `E_US`, workload path | East US API/web, gateway and regional clustering | Region-targeted usable agent requests; reduced replicas can indicate diminished capacity | S4, S5: observed 2/2 ready deployments and dependency bindings | G3, G4, G6 |
| `E_AI`, resource-backed role; per-deployment children pending | Shared AI account; five application-configured deployments | Successful inference with acceptable first-token delay and token delivery; distinguish throttling, errors and latency | S5, S6, S8: configured app dependencies and available metric dimensions | G2, G6, G8, G9 |
| `E_DATA`, resource-backed workload role | Shared Cosmos grain storage, verified for East US | Application state reads/writes succeed within agreed expectations | S5, S7: East US points to single-region shared Cosmos | G4, G6-G9 |
| `E_CLUSTER_US`, resource-backed workload role | Regional East US Cosmos clustering | Required membership/clustering operations remain usable | S5, S7: explicit East US clustering binding | G4, G6, G8 |

### Candidate signals

| Entity | Candidate evidence | Required verification |
|---|---|---|
| `E_AVAIL`, `E_EDGE` | Multi-location synthetic agent request through Front Door; validate a usable response | Safe request, authentication, execution cost, expected output, interval and failure window |
| `E_SE`, `E_US` | Region-targeted agent request, API/web ready replicas, gateway errors and request success | Actual regional target, Sweden bindings, freshness and distinction between traffic absence and failure |
| `E_LATENCY` | Application-observed p95 time to first token and completion time | Span or custom timing semantics, streaming events, retries, units, sample counts and aggregation window |
| `E_AI` | Provider `TimeToResponse`, `TimeToLastByte`, `NormalizedTimeBetweenTokens`; `ModelRequests` split by status/deployment | App-used deployments, actual samples, metric semantics and appropriate dimensions; averages cannot establish p95 |
| `E_DATA`, `E_CLUSTER_US` | Application dependency failures and latency; Cosmos request failures and throttling | Exact definitions, app/database attribution, model-identity access and accepted thresholds |

These are signal proposals, not executed queries, verified measurements or configuration. Avoid combining different models and streaming modes into one undifferentiated latency value. Keep regional caller location distinct from provider metric region.

## Gaps and open decisions

| ID | Affected intent | Known evidence and missing decision | Required resolution | State |
|---|---|---|---|---|
| G1 | Model boundaries and ownership | Workload, AKS, AI and data owners not supplied | Confirm team/organizational/legal boundaries before selecting separate models | Open |
| G2 | Inference performance | No numeric latency objectives | Agree first-token/completion targets, degraded/unhealthy limits, sample minima and windows by model/mode | Open |
| G3 | Availability and redundancy | Two equal-priority enabled origins; Germany disabled; session affinity enabled | Agree availability objective, failover tolerance, expected regions, capacity criteria and downtime accounting | Open |
| G4 | User journey and probes | `/health` paths observed; handler semantics and full request contract unknown | Confirm a safe representative agent request, usable-response assertion, state/auth dependencies and probe dependency coverage | Open |
| G5 | Inventory and Sweden path | Generic and service-specific reads conflict; Sweden Kubernetes context selection blocked | Reconcile scoped inventories and verify Sweden workload readiness/bindings through an authorized read surface | Open |
| G6 | Measurement coverage | Monitoring settings and metric definitions exist; no samples queried | Verify ingestion, sampling, dimensions, cardinality, freshness, units and caller versus model-identity access | Open |
| G7 | Regional isolation | East US depends on Sweden-hosted shared grain storage and one AI account | Verify Sweden dependencies, regional-failure impact, recovery paths and application retry/fallback behavior | Open |
| G8 | Dependency membership | Configured resources do not prove runtime use; other resource types exist in scope | Establish deployment usage and request-path dependencies before adding storage, messaging, registry, Key Vault or machine-learning workspace entities | Open |
| G9 | Root, nesting and rollup contract | No selected API/configuration or platform model targets observed | Verify service root contract, alternative-path aggregation, impact and Unknown handling; resolve exact target IDs/access if nesting is selected | Open |

## Intent acceptance

| Concrete intent | State | User reference |
|---|---|---|
| Read-only discovery in the named subscription | Confirmed scope only | S2 |
| Create this modelspec from the discussion | Requested documentation | User message "make a #file:modelspec.md"; 2026-10-20; message ID unavailable |
| Model purpose/boundaries, entity meanings, candidate signals, thresholds and relationship/rollup behavior | Pending explicit review | No acceptance supplied |
| Configuration authoring, deployment, permission grants or other Azure writes | Not authorized | No approval supplied |