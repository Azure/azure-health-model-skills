# Health model: Azure Health Model Demo (ARM-only draft)

## What does health mean for this workload?

- The Health Pulse home endpoint and Azure MCP health endpoint return the expected HTTP status from their configured synthetic-test locations.
- This draft measures endpoint availability only. It does not show that an agent task, MCP tool call, Playground conversation, or data operation succeeds end to end.

## Health modelling strategy

| Model Name | Purpose and platform/workload role | Owner and team/organizational/legal boundary | Tenant, subscription and resource scope | Sources or gap | Status |
|---|---|---|---|---|---|
| M_HEALTH_PULSE | Draft availability model for the `azure-health-model-demo` deployment | Unknown; G_OWNER | Subscription `6fc552c5-06b6-43d7-ac70-2f1eda1be033`, resource group `rg-anboahmdemo`; scope needs confirmation | S_ARM; G_FLOW_SCOPE | new |

## High-level health model diagram

```mermaid
flowchart TB
    ROOT["M_ROOT: Azure Health Model Demo<br/>Rollup: WorstOf (proposed)"]
    HOME["F_HOME: Reach Health Pulse home page<br/>Target: 99.9% (proposed)"]
    MCP["F_MCP: Reach MCP health endpoint<br/>Target: 99.9% (proposed)"]
    HOME_COMPONENT["C_HOME: Health Pulse web endpoint"]
    MCP_COMPONENT["C_MCP: MCP health endpoint"]
    WEB["R_HOME: Container App ca-anboahmdemo-web"]
    MCP_APP["R_MCP: Container App ca-anboahmdemo-mcp"]
    HOME_SIGNAL["SIG_HOME: Home test failures<br/>15m; Degraded >10%, Unhealthy >30% (proposed)"]
    MCP_SIGNAL["SIG_MCP: MCP test failures<br/>15m; Degraded >10%, Unhealthy >30% (proposed)"]
    ROOT --> HOME
    ROOT --> MCP
    HOME --> HOME_COMPONENT --> WEB
    MCP --> MCP_COMPONENT --> MCP_APP
    WEB -.-> HOME_SIGNAL
    MCP_APP -.-> MCP_SIGNAL
```

## User concerns and priorities

| Concern or priority | User impact and service expectations | Sources or gap | Status |
|---|---|---|---|
| G_CONCERN: No concern supplied | Business impact, urgency, and service expectations are unknown | User input requested in Q_CONCERNS | new |

## User flows

| Flow | User outcome and steps | Health objective | Dependencies and resources | Sources or gap | Status |
|---|---|---|---|---|---|
| F_HOME | Candidate only: open the Health Pulse home page. The configured check is a side-effect-free GET of `/` expecting HTTP 200; representativeness is unconfirmed. | 99.9% over 30 days (proposed; Q_HOME_OBJECTIVE) | C_HOME; `Microsoft.App/containerApps/ca-anboahmdemo-web` | S_ARM; G_FLOW_SCOPE | new |
| F_MCP | Candidate only: reach the MCP health endpoint. The configured check is a side-effect-free GET of `/health` expecting HTTP 200; this does not prove a successful tool call. | 99.9% over 30 days (proposed; Q_MCP_OBJECTIVE) | C_MCP; `Microsoft.App/containerApps/ca-anboahmdemo-mcp` | S_ARM; G_FLOW_SCOPE | new |

## System flows

| Flow | System interactions | Health objective | Dependencies and resources | Sources or gap | Status |
|---|---|---|---|---|---|
| C_HOME | Serves the home endpoint tested from three locations every five minutes | Inherits F_HOME | R_HOME | S_ARM; G_SIGNAL_VALIDATION | new |
| C_MCP | Serves the MCP `/health` endpoint tested from three locations every five minutes | Inherits F_MCP | R_MCP | S_ARM; G_SIGNAL_VALIDATION | new |

## Alerts

| Alert | Confirmed placement and health objective | Existing rule and suitability | Sources, lookup coverage or gap | Status |
|---|---|---|---|---|
| A_HOME | Proposed on F_HOME when Unhealthy; placement, state, severity, and destination unconfirmed | No health-model alert rule is declared in the supplied template. Application Insights proactive-detection settings are present but do not establish a model alert. | S_ARM; G_HOME_ALERT; G_ALERT_DESTINATIONS; G_ALERT_RULES | new |
| A_MCP | Proposed on F_MCP when Unhealthy; placement, state, severity, and destination unconfirmed | No health-model alert rule is declared in the supplied template. | S_ARM; G_MCP_ALERT; G_ALERT_DESTINATIONS; G_ALERT_RULES | new |

## Shared source material

### S_ARM: supplied ARM deployment template

- Evidence class: Source fact about deployment configuration, not verified live state.
- Original location/reference: `.arm_blob/arm_blob.json`.
- Precise locator and version: `contentVersion` 1.0.0.0; `.resources[]` entries for `Microsoft.App/containerApps`, `Microsoft.Insights/webtests`, `microsoft.insights/components`, `Microsoft.OperationalInsights/workspaces`, and `Microsoft.CognitiveServices/accounts/projects`. No immutable revision supplied.
- Status: done

### S_USER: planning constraints

- Evidence class: User-stated fact.
- Original location/reference: This conversation.
- Precise locator and version: Use the ARM blob and Azure MCP; no direct internet access, file discovery, or interactive questions; answers will be provided later. Original timestamp unavailable.
- Status: done

### S_ACR: scoped Azure Container Registry lookup

- Evidence class: Observed result.
- Original location/reference: Azure MCP `acr_registry_list` and `acr_registry_repository_list` for subscription `6fc552c5-06b6-43d7-ac70-2f1eda1be033`, resource group `rg-anboahmdemo`, registry `acrahmiqub3z72xhlxs`.
- Precise locator and version: Both returned HTTP 403 `AuthorizationFailed` for `Microsoft.Resources/subscriptions/read`; no registry or repository result obtained. Observed 2026-11-27.
- Status: done

### S_AZURE_MCP_TROUBLESHOOTING: Azure MCP authorization guidance

- Evidence class: Official documentation retrieved through Azure MCP.
- Original location/reference: Azure MCP Server concepts, Error handling and retry logic, https://learn.microsoft.com/azure/developer/azure-mcp-server/concepts#error-handling-and-retry-logic.
- Precise locator and version: 403 may indicate missing RBAC at the requested scope, wrong subscription or tenant context, or an unintended signed-in account. No access change or tenant guess was made.
- Status: done

## User input and decisions

| Input or decision and affected items | Attribution and source | Input/decision date/time | Recorded at | Status |
|---|---|---|---|---|
| Planning constraints; no user flows, objectives, concerns, owners, or alert choices supplied for this ARM-only draft | User; S_USER | Original timestamp unavailable | 2026-11-27; capture time unavailable | done |

## Derived entity plan

| Model and entity identity/role | Flows, resources and dependencies | Proposed health meaning and user impact | Supporting sources and short derivation | Evidence gaps or conflicts | Intent acceptance | Status |
|---|---|---|---|---|---|---|
| M_HEALTH_PULSE / M_ROOT; model root | Root for F_HOME and F_MCP | Proposed WorstOf rollup; no separate objective | S_ARM identifies the workload tag; the root is required | G_FLOW_SCOPE; G_ROLLUP | Pending | new |
| M_HEALTH_PULSE / F_HOME; user-flow entity | Depends on C_HOME | Availability of the home endpoint; objective and failure limits are proposals | S_ARM contains an enabled home-page GET test, not a confirmed user journey | G_FLOW_SCOPE; G_HOME_OBJECTIVE; G_HOME_THRESHOLDS; G_HOME_ALERT | Pending | new |
| M_HEALTH_PULSE / C_HOME; system-component entity | Home endpoint backed by R_HOME | Inherits resource health; no copied signal | S_ARM tags the web Container App as service `web` | G_SIGNAL_VALIDATION | Pending | new |
| M_HEALTH_PULSE / R_HOME; resource entity | `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-anboahmdemo/providers/Microsoft.App/containerApps/ca-anboahmdemo-web` | Endpoint availability measured by the linked synthetic check | S_ARM declares the app, home test, and Application Insights link | G_SIGNAL_VALIDATION | Pending | new |
| M_HEALTH_PULSE / F_MCP; user-flow entity | Depends on C_MCP | Availability of `/health`; not a measure of successful tool calls | S_ARM contains an enabled MCP health GET test | G_FLOW_SCOPE; G_MCP_OBJECTIVE; G_MCP_THRESHOLDS; G_MCP_ALERT | Pending | new |
| M_HEALTH_PULSE / C_MCP; system-component entity | MCP health endpoint backed by R_MCP | Inherits resource health; no copied signal | S_ARM tags the Container App as service `mcp` | G_SIGNAL_VALIDATION | Pending | new |
| M_HEALTH_PULSE / R_MCP; resource entity | `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-anboahmdemo/providers/Microsoft.App/containerApps/ca-anboahmdemo-mcp` | Endpoint availability measured by the linked synthetic check | S_ARM declares the app and matching `/health` test | G_SIGNAL_VALIDATION | Pending | new |

## Signals

| Signal | Entity | Kind and data source | Measurement | Degraded and unhealthy rule | Sources or gap | Verification | Status |
|---|---|---|---|---|---|---|---|
| SIG_HOME | R_HOME | Log Analytics KQL on `/subscriptions/6fc552c5-06b6-43d7-ac70-2f1eda1be033/resourceGroups/rg-anboahmdemo/providers/Microsoft.OperationalInsights/workspaces/law-anboahmdemo` | Draft: `availabilityResults \| where name == "Health Pulse home page" and timestamp >= ago(15m) \| summarize total=count(), failures=countif(success == false) \| extend failurePercent=iff(total == 0, real(null), 100.0 * todouble(failures) / todouble(total)) \| where isnotnull(failurePercent) \| project failurePercent`. One numeric percentage; 15-minute window. | Degraded >10%; Unhealthy >30% (proposed; Q_HOME_DEGRADED and Q_HOME_UNHEALTHY) | S_ARM; G_SIGNAL_VALIDATION; G_HOME_THRESHOLDS | Not run; test-name field, table, and numeric output need live verification | new |
| SIG_MCP | R_MCP | Log Analytics KQL on the same workspace | Draft: `availabilityResults \| where name == "Azure MCP health" and timestamp >= ago(15m) \| summarize total=count(), failures=countif(success == false) \| extend failurePercent=iff(total == 0, real(null), 100.0 * todouble(failures) / todouble(total)) \| where isnotnull(failurePercent) \| project failurePercent`. One numeric percentage; 15-minute window. | Degraded >10%; Unhealthy >30% (proposed; Q_MCP_DEGRADED and Q_MCP_UNHEALTHY) | S_ARM; G_SIGNAL_VALIDATION; G_MCP_THRESHOLDS | Not run; test-name field, table, and numeric output need live verification | new |

## Gaps and open decisions

| Gap or conflict | Category | Affected items | Known evidence and alternatives | Required resolution and owner | Status |
|---|---|---|---|---|---|
| G_FLOW_SCOPE: Intended user flows and model scope are unknown | user input | M_HEALTH_PULSE, F_HOME, F_MCP | S_ARM defines two endpoint checks and also deploys Playground and agent-related resources; a check does not prove a user journey | Select or describe covered outcomes in Q_FLOW_SCOPE; workload owner | new |
| G_CONCERN: User impact and operational priorities are unknown | user input | Model, flow objectives, alerts | No concerns or commitments supplied | Answer Q_CONCERNS; workload owner | new |
| G_OWNER: Model owner is unknown | user input | M_HEALTH_PULSE | No team or owner in S_ARM | Answer Q_OWNER; workload owner | new |
| G_HOME_OBJECTIVE: Home-flow objective is not supplied | user input | F_HOME | 99.9% over 30 days is a proposal only | Answer Q_HOME_OBJECTIVE | new |
| G_MCP_OBJECTIVE: MCP-flow objective is not supplied | user input | F_MCP | 99.9% over 30 days is a proposal only | Answer Q_MCP_OBJECTIVE | new |
| G_HOME_THRESHOLDS: Home-check failure limits are not supplied | user input | SIG_HOME, F_HOME | Proposed 10% Degraded and 30% Unhealthy; sample count varies with retries | Answer Q_HOME_DEGRADED and Q_HOME_UNHEALTHY | new |
| G_MCP_THRESHOLDS: MCP-check failure limits are not supplied | user input | SIG_MCP, F_MCP | Proposed 10% Degraded and 30% Unhealthy; sample count varies with retries | Answer Q_MCP_DEGRADED and Q_MCP_UNHEALTHY | new |
| G_HOME_ALERT: Home alert placement, state, and severity are undecided | user input | A_HOME | No health-model alert declared in S_ARM | Answer Q_HOME_ALERT, Q_HOME_ALERT_STATES, and Q_HOME_ALERT_SEVERITY | new |
| G_MCP_ALERT: MCP alert placement, state, and severity are undecided | user input | A_MCP | No health-model alert declared in S_ARM | Answer Q_MCP_ALERT, Q_MCP_ALERT_STATES, and Q_MCP_ALERT_SEVERITY | new |
| G_ALERT_DESTINATIONS: Alert recipients are unknown | user input | A_HOME, A_MCP | No action group declared in S_ARM | Answer Q_HOME_ACTION_GROUP and Q_MCP_ACTION_GROUP if alerts are enabled | new |
| G_ALERT_RULES: Existing alert-rule inventory is incomplete | research/lookup | A_HOME, A_MCP | Only the supplied template was examined; absence from the template does not prove absence in Azure | Inspect only the agreed scope when authorized; planner/operator | new |
| G_SIGNAL_VALIDATION: Availability queries and live data are unverified | research/lookup | SIG_HOME, SIG_MCP | S_ARM links enabled five-minute tests to Application Insights and a workspace, but provides no query results | Verify table, fields, test names, no-data behavior, and numeric output during build | new |
| G_PLAYGROUND_SCOPE: Playground and agent tasks may be in scope | user input | M_HEALTH_PULSE | S_ARM deploys Playground apps, a Foundry project described as hosting the task agent, Cosmos DB, Storage, and Event Hubs; no user outcome is established | Select or describe additional flows in Q_FLOW_SCOPE | new |
| G_ROLLUP: Rollup policy is not specified | assumption | M_ROOT and flows | WorstOf is a simple proposed starting point | Review when confirming model intent | new |
| G_WINDOW: Signal window is not specified by a user | assumption | SIG_HOME, SIG_MCP | 15 minutes is proposed to collect several samples from five-minute checks | Review against measured cadence during build | new |

## Intent acceptance

| Concrete intent and affected models/entities | State | Attributable user acceptance/reference | Status |
|---|---|---|---|
| Scope, candidate flows, objectives, thresholds, rollup, and alerts | Pending; all values and flows are proposals | No acceptance supplied | new |