# Health model modelspec: Azure Health Model Demo

## What does health mean for my workload?

- The web experience, MCP service, and playground work for their users.
- Their backing services can handle requests and preserve the data each flow needs.

## Health modelling strategy

| Model Name | Purpose and platform/workload role | Owner and team/organizational/legal boundary | Tenant, subscription and resource scope | Sources or gap | Status |
|----------------|------------------------------------|---------------------------------------------|-----------------------------------------|----------------------|--------|
| M_AHMDEMO | Health of the deployed Azure Health Model Demo; workload role is inferred from ARM tags and service settings. | Unknown; G_OWNER. | Environment `anboahmdemo`, resource group `rg-anboahmdemo`; subscription ID is not copied into this plan. Confirm the deployment scope before building. | S_001, G_OWNER, G_SCOPE | new |

## High-level health model diagram

```mermaid
flowchart TB
    M_ROOT["M_AHMDEMO: Azure Health Model Demo"]
    E_WEB["E_WEB: Use the web experience"]
    E_MCP["E_MCP: Call the MCP service"]
    E_PLAY["E_PLAY: Use Playground conversations"]

    E_WEB_UI["E_WEB_UI: Web interface"]
    R_WEB["R_WEB: Container Apps: ca-anboahmdemo-web"]
    E_WEB_TOOLS["E_WEB_TOOLS: Agent and tool access"]
    R_WEB_MCP["R_WEB_MCP: Container Apps: ca-anboahmdemo-mcp"]
    E_WEB_MODEL["E_WEB_MODEL: Model responses"]
    R_WEB_AI["R_WEB_AI: Azure AI Services: aif-anboahmdemo-iqub3z72xhlxs / gpt-54-mini"]
    E_WEB_SESSIONS["E_WEB_SESSIONS: Saved sessions"]
    R_WEB_BLOB["R_WEB_BLOB: Storage: stahmiqub3z72xhlxs / sessions"]

    E_MCP_HANDLER["E_MCP_HANDLER: Azure tool routing"]
    R_MCP["R_MCP: Container Apps: ca-anboahmdemo-mcp"]

    E_PLAY_UI["E_PLAY_UI: Playground interface"]
    R_PLAY["R_PLAY: Container Apps: ca-anboahmdemo-playground"]
    E_PLAY_SERVICE["E_PLAY_SERVICE: Conversation service"]
    R_PLAY_MCP["R_PLAY_MCP: Container Apps: ca-anboahmdemo-playground-mcp"]
    E_PLAY_DATA["E_PLAY_DATA: Conversation records"]
    R_COSMOS["R_COSMOS: Cosmos DB: cosmos-anboahmdemo-iqub3z72xhlxs / playground"]
    E_PLAY_MODEL["E_PLAY_MODEL: Model responses"]
    R_PLAY_AI["R_PLAY_AI: Azure AI Services: aif-anboahmdemo-iqub3z72xhlxs / gpt-54-mini"]

    SIG_WEB_AVAIL["SIG_WEB_AVAIL: Web availability test"]
    SIG_MCP_AVAIL["SIG_MCP_AVAIL: MCP health test"]
    SIG_WEB_REPLICAS["SIG_WEB_REPLICAS: Web replicas"]
    SIG_WEB_5XX["SIG_WEB_5XX: Web failed requests"]
    SIG_MCP_REPLICAS["SIG_MCP_REPLICAS: MCP replicas"]
    SIG_MCP_5XX["SIG_MCP_5XX: MCP failed requests"]
    SIG_BLOB_AVAIL["SIG_BLOB_AVAIL: Blob availability"]
    SIG_PLAY_REPLICAS["SIG_PLAY_REPLICAS: Playground replicas"]
    SIG_PLAY_5XX["SIG_PLAY_5XX: Playground failed requests"]
    SIG_PLAY_MCP_REPLICAS["SIG_PLAY_MCP_REPLICAS: Playground service replicas"]
    SIG_PLAY_MCP_5XX["SIG_PLAY_MCP_5XX: Playground service failed requests"]
    SIG_COSMOS_429["SIG_COSMOS_429: Cosmos failed requests"]
    SIG_WEB_AI["SIG_WEB_AI: Web model availability"]
    SIG_PLAY_AI["SIG_PLAY_AI: Playground model availability"]

    M_ROOT --> E_WEB & E_MCP & E_PLAY
    E_WEB --> E_WEB_UI & E_WEB_TOOLS & E_WEB_MODEL & E_WEB_SESSIONS
    E_WEB_UI --> R_WEB
    E_WEB_TOOLS --> R_WEB_MCP
    E_WEB_MODEL --> R_WEB_AI
    E_WEB_SESSIONS --> R_WEB_BLOB
    E_MCP --> E_MCP_HANDLER
    E_MCP_HANDLER --> R_MCP
    E_PLAY --> E_PLAY_UI & E_PLAY_SERVICE & E_PLAY_DATA & E_PLAY_MODEL
    E_PLAY_UI --> R_PLAY
    E_PLAY_SERVICE --> R_PLAY_MCP
    E_PLAY_DATA --> R_COSMOS
    E_PLAY_MODEL --> R_PLAY_AI

    E_WEB -.-> SIG_WEB_AVAIL
    E_MCP -.-> SIG_MCP_AVAIL
    R_WEB -.-> SIG_WEB_REPLICAS & SIG_WEB_5XX
    R_WEB_MCP & R_MCP -.-> SIG_MCP_REPLICAS & SIG_MCP_5XX
    R_WEB_BLOB -.-> SIG_BLOB_AVAIL
    R_PLAY -.-> SIG_PLAY_REPLICAS & SIG_PLAY_5XX
    R_PLAY_MCP -.-> SIG_PLAY_MCP_REPLICAS & SIG_PLAY_MCP_5XX
    R_COSMOS -.-> SIG_COSMOS_429
    R_WEB_AI -.-> SIG_WEB_AI
    R_PLAY_AI -.-> SIG_PLAY_AI

    classDef model fill:#164e63,stroke:#0891b2,color:#ffffff,stroke-width:2px
    classDef journey fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef system fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef resource fill:#f1f5f9,stroke:#64748b,color:#0f172a
    classDef signal fill:#fef3c7,stroke:#b45309,color:#78350f
    class M_ROOT model
    class E_WEB,E_MCP,E_PLAY journey
    class E_WEB_UI,E_WEB_TOOLS,E_WEB_MODEL,E_WEB_SESSIONS,E_MCP_HANDLER,E_PLAY_UI,E_PLAY_SERVICE,E_PLAY_DATA,E_PLAY_MODEL system
    class R_WEB,R_WEB_MCP,R_WEB_AI,R_WEB_BLOB,R_MCP,R_PLAY,R_PLAY_MCP,R_COSMOS,R_PLAY_AI resource
    class SIG_WEB_AVAIL,SIG_MCP_AVAIL,SIG_WEB_REPLICAS,SIG_WEB_5XX,SIG_MCP_REPLICAS,SIG_MCP_5XX,SIG_BLOB_AVAIL,SIG_PLAY_REPLICAS,SIG_PLAY_5XX,SIG_PLAY_MCP_REPLICAS,SIG_PLAY_MCP_5XX,SIG_COSMOS_429,SIG_WEB_AI,SIG_PLAY_AI signal
```

## User concerns and priorities

| Concern or priority | User impact and service expectations | Sources or gap | Status |
|---------------------|--------------------------------------|----------------|--------|
| C_FLOWS | The user selected the web experience, MCP service calls, and Playground conversations and accepted their proposed targets and failure thresholds. Relative business importance remains unknown. | S_002, S_006 | new |

## User flows

| Flow | User outcome and steps | Health objective | Dependencies and resources | Sources or gap | Status |
|------|------------------------|------------------|----------------------------|----------------|--------|
| E_WEB | Use the web experience. Exact user actions and completion criteria are not in the ARM export. | 99.9% confirmed; Degraded above 1% and Unhealthy above 5% failed tests over one hour. | Web app, MCP endpoint, Azure AI model, session blob storage. | S_001, S_002, S_006, G_WEB_FLOW | new |
| E_MCP | Call the MCP service. The provided check only requests `/health`; tool-call behavior is not established. | 99.9% confirmed; Degraded above 1% and Unhealthy above 5% failed tests over one hour. | MCP Container App and its Azure access identity. | S_001, S_002, S_006, G_MCP_FLOW | new |
| E_PLAY | Use Playground conversations. The ARM configuration names a playground UI, MCP service, Cosmos database, and model endpoint. | 99.9% confirmed; Degraded above 1% and Unhealthy above 5% failed conversations over one hour. | Playground UI and MCP apps, Cosmos DB, Azure AI model. | S_001, S_002, S_006, G_PLAY_FLOW | new |

## System flows

| Flow | System interactions | Health objective | Dependencies and resources | Sources or gap | Status |
|------|---------------------|------------------|----------------------------|----------------|--------|
| E_WEB_UI | Serve the web interface. | Follows E_WEB. | `ca-anboahmdemo-web`. | S_001, G_WEB_FLOW | new |
| E_WEB_TOOLS | The web app is configured with an MCP URL and an agent configuration. | Follows E_WEB. | `ca-anboahmdemo-mcp`. | S_001, G_WEB_FLOW | new |
| E_WEB_MODEL | The web app is configured with a Foundry project endpoint and agent name. | Follows E_WEB. | AI Services account `aif-anboahmdemo-iqub3z72xhlxs`, project `proj-anboahmdemo`, deployment `gpt-54-mini`. | S_001, G_MODEL_TELEMETRY | new |
| E_WEB_SESSIONS | Keep web sessions in the configured blob container. | Follows E_WEB. | Storage account `stahmiqub3z72xhlxs`, blob container `sessions`. | S_001, G_SESSION_TELEMETRY | new |
| E_MCP_HANDLER | Receive MCP requests and route Azure tools. | Follows E_MCP. | `ca-anboahmdemo-mcp`; identity is supporting access configuration, not a separate health entity. | S_001, G_MCP_FLOW | new |
| E_PLAY_UI | Serve the Playground interface. | Follows E_PLAY. | `ca-anboahmdemo-playground`. | S_001, G_PLAY_FLOW | new |
| E_PLAY_SERVICE | Handle Playground conversation requests. | Follows E_PLAY. | `ca-anboahmdemo-playground-mcp`. | S_001, G_PLAY_FLOW | new |
| E_PLAY_DATA | Read and write Playground records. | Follows E_PLAY. | Cosmos DB `cosmos-anboahmdemo-iqub3z72xhlxs`, database `playground`, containers `players`, `runs`, and `tables`. | S_001, G_PLAY_FLOW | new |
| E_PLAY_MODEL | Use the configured model endpoint. | Follows E_PLAY. | AI Services account `aif-anboahmdemo-iqub3z72xhlxs`; endpoint/deployment relationship requires runtime confirmation. | S_001, G_MODEL_TELEMETRY | new |

## Alerts

| Alert | Confirmed placement and health objective | Existing rule and suitability | Sources, lookup coverage or gap | Status |
|-------|-----------------------------------------|-------------------------------|---------------------------------|--------|
| A_USER_FLOWS | Confirmed on E_WEB, E_MCP, and E_PLAY when Degraded or Unhealthy; severity 3 (Informational). Recipient remains unknown. | No alert-rule resource appears in this ARM template. Live alert rules were not queried. | S_001, S_006, G_ALERT_LOOKUP, G_ALERT_RECIPIENT | new |

## Shared source material

### S_001: User-provided ARM deployment template

- Evidence class: Source fact.
- Original location/reference: `../../.arm_blob/arm_blob.json`.
- Precise locator and version: `/resources` and `/parameters`; `contentVersion` is `1.0.0.0`. The export time and whether it matches the current deployment are unavailable.
- Status: new

### S_002: Selected user flows

- Evidence class: User confirmation.
- Original location/reference: Response to the flow-selection form in this conversation.
- Precise locator and version: Selected “Web experience”, “MCP service calls”, and “Playground conversations”. Original response time is unavailable; recorded at 2026-11-27T13:58:51+01:00.
- Status: done

### S_003: Health model guidance

- Evidence class: Source fact.
- Original location/reference: [Azure Well-Architected health modeling](https://learn.microsoft.com/en-us/azure/well-architected/design-guides/health-modeling) and [Azure Monitor health model concepts](https://learn.microsoft.com/en-us/azure/azure-monitor/health-models/concepts).
- Precise locator and version: Public Microsoft Learn pages read on 2026-11-27; the concepts page describes entities, relationships, and health states.
- Status: new

### S_004: Azure Monitor metric references

- Evidence class: Source fact.
- Original location/reference: [Container Apps metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-app-containerapps-metrics), [Cosmos DB metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-documentdb-databaseaccounts-metrics), [Cognitive Services metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-cognitiveservices-accounts-metrics), and [Storage account metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-storage-storageaccounts-metrics).
- Precise locator and version: Public Microsoft Learn supported-metrics pages read on 2026-11-27. The ARM export’s resource metric values have not been queried.
- Status: new

### S_005: Application Insights availability result schema

- Evidence class: Source fact.
- Original location/reference: [AppAvailabilityResults table reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/appavailabilityresults).
- Precise locator and version: Public Microsoft Learn table reference read on 2026-11-27; includes `Name`, `Success`, and `TimeGenerated`.
- Status: new

### S_006: User accepted plan proposals

- Evidence class: User confirmation.
- Original location/reference: User message in this conversation: “take all proposals as the user supplied inaswers and finishg the plan”.
- Precise locator and version: User accepted every proposed answer and proposed signal threshold in this plan for planning purposes. Recorded at 2026-11-27T14:09:27.286+01:00.
- Status: done

### S_007: Azure MCP access failure

- Evidence class: Observed result.
- Original location/reference: `azure-mcp-server-dev` Azure MCP calls.
- Precise locator and version: `group_resource_list` and `monitor_healthmodels_list` both returned HTTP 403 `AuthorizationFailed` for `Microsoft.Resources/subscriptions/read`. Existing resources, models, metrics, and alert rules could not be inspected. Exact response time is unavailable; recorded during this session on 2026-11-27.
- Status: done

## User input and decisions

| Input or decision and affected items | Attribution and source | Input/decision date/time | Recorded at | Status |
|-------------------------------------|------------------------|--------------------------|-------------|--------|
| Include E_WEB, E_MCP, and E_PLAY as the candidate user-flow scope; S_006 later confirmed their proposed targets, thresholds, and alert choices. | User; S_002, conversation flow-selection response. | Original time unavailable. | 2026-11-27T13:58:51+01:00 | done |
| Q_WEB_OBJECTIVE: “What availability target should the web experience meet?” Answer: 99.9%. | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_MCP_OBJECTIVE: “What availability target should MCP service calls meet?” Answer: 99.9%. | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_PLAY_OBJECTIVE: “What availability target should Playground conversations meet?” Answer: 99.9%. | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_WEB_FAILURES: “At what rolling one-hour failed-test percentage should the web experience turn Unhealthy?” Answer: above 5%; accepted the associated Degraded threshold above 1%. | User (@abossard); S_006, accepted proposed values. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_MCP_FAILURES: “At what rolling one-hour failed-test percentage should MCP service calls turn Unhealthy?” Answer: above 5%; accepted the associated Degraded threshold above 1%. | User (@abossard); S_006, accepted proposed values. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_PLAY_FAILURES: “After an end-to-end check is added, at what rolling one-hour failed-conversation percentage should Playground turn Unhealthy?” Answer: above 5%; accepted the associated Degraded threshold above 1%. | User (@abossard); S_006, accepted proposed values. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_PLAY_TEST: “Should the plan add an end-to-end availability test for Playground conversations?” Answer: yes; implementation and verification are still pending. | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_ALERT_SCOPE: “Which user flows should have health alerts?” Answer: E_WEB, E_MCP, and E_PLAY. | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Q_ALERT_SEVERITY: “What severity should alerts on these flows use?” Answer: severity 3 (Informational). | User (@abossard); S_006, accepted proposed value. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |
| Accept the remaining proposed resource-signal thresholds in the Signals table as initial values; live metric availability and behavior still require verification. | User (@abossard); S_006, accepted the plan's proposed signal thresholds. | 2026-11-27T14:09:27.286+01:00 | 2026-11-27T14:09:27.286+01:00 | done |

## Derived entity plan

| Model and entity identity/role | Flows, resources and dependencies | Proposed health meaning and user impact | Supporting sources and short derivation | Evidence gaps or conflicts | Intent acceptance | Status |
|-------------------------------|-----------------------------------|-----------------------------------------|-----------------------------------------|----------------------------|-------------------|--------|
| M_AHMDEMO; M_ROOT; model root | Root for E_WEB, E_MCP, and E_PLAY. | Worst health of the selected flows. No separate target proposed. | S_001, S_002; selected environment tag and user-selected flow scope. | G_SCOPE, G_OWNER | Flow scope accepted; model design pending. | new |
| M_AHMDEMO; E_WEB; user flow | Web interface, MCP endpoint, model, and session storage. | 99.9% objective; Degraded above 1% and Unhealthy above 5% failed tests over one hour. | S_001 environment variables and home availability test; S_002 selected the flow; S_006 confirmed proposed values. | G_WEB_FLOW, G_PLAY_TEST_COVERAGE | Accepted for planning; endpoint behavior needs verification. | new |
| M_AHMDEMO; E_WEB_UI; system component | `ca-anboahmdemo-web`. | Web interface request handling. | S_001 `azd-service-name=web`, ingress, and test target. | G_WEB_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_WEB; resource entity | Container App `ca-anboahmdemo-web`. | Healthy with a replica and accepted request-failure thresholds. | S_001; S_004 confirms `Replicas` and `Requests` metrics; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_WEB_TOOLS; system component | MCP endpoint `ca-anboahmdemo-mcp`. | Required tool calls can reach the MCP endpoint. | S_001 web `MCP_URL` setting; relationship is inferred and needs runtime confirmation. | G_WEB_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_WEB_MCP; resource entity | Container App `ca-anboahmdemo-mcp`. | Healthy with a replica and accepted request-failure thresholds. | S_001; S_004 confirms `Replicas` and `Requests` metrics; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_WEB_MODEL; system component | AI Services model deployment. | Model requests succeed within the accepted failure threshold; no latency target supplied. | S_001 web Foundry settings; deployment `gpt-54-mini`; S_006 accepted the failure threshold. | G_MODEL_TELEMETRY | Accepted for planning; runtime mapping needs verification. | new |
| M_AHMDEMO; R_WEB_AI; resource entity | AI Services account `aif-anboahmdemo-iqub3z72xhlxs`, project `proj-anboahmdemo`, deployment `gpt-54-mini`. | Model availability; no latency target supplied. | S_001; S_004 documents `AzureOpenAIAvailabilityRate` and `AzureOpenAITimeToResponse`; S_006 accepted thresholds. | G_MODEL_TELEMETRY | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_WEB_SESSIONS; system component | Blob container `sessions`. | Session reads and writes succeed. | S_001 web `SESSIONS_CONTAINER_URL` and container definition. | G_SESSION_TELEMETRY | Pending detailed intent. | new |
| M_AHMDEMO; R_WEB_BLOB; resource entity | Storage account `stahmiqub3z72xhlxs`, blob container `sessions`. | Storage availability. | S_001; S_004 documents the `Availability` metric. | G_METRICS_LIVE, G_SESSION_TELEMETRY | Pending detailed intent. | new |
| M_AHMDEMO; E_MCP; user flow | MCP request handling. | 99.9% objective; Degraded above 1% and Unhealthy above 5% failed tests over one hour. `/health` alone does not prove a successful tool call. | S_001 MCP web test and app environment; S_002 selected the flow; S_006 confirmed proposed values. | G_MCP_FLOW | Accepted for planning; tool-call behavior needs verification. | new |
| M_AHMDEMO; E_MCP_HANDLER; system component | MCP Container App `ca-anboahmdemo-mcp`. | MCP endpoint and Azure tool routing work. | S_001 MCP service tag, managed identity setting, and `/health` test. | G_MCP_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_MCP; resource entity | Container App `ca-anboahmdemo-mcp`. | Healthy with a replica and accepted request-failure thresholds. | S_001; S_004 confirms `Replicas` and `Requests` metrics; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_PLAY; user flow | Playground UI, Playground MCP service, Cosmos DB, and model endpoint. | 99.9% objective; Degraded above 1% and Unhealthy above 5% failed conversations over one hour. User approved an end-to-end test, which remains to be added. | S_001 environment settings and Cosmos entities; S_002 selected the flow; S_006 confirmed values and test decision. | G_PLAY_FLOW, G_PLAY_TEST | Accepted for planning; behavior and test need verification. | new |
| M_AHMDEMO; E_PLAY_UI; system component | `ca-anboahmdemo-playground`. | Playground interface request handling. | S_001 `azd-service-name=playground`, ingress, and `MCP_URL`. | G_PLAY_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_PLAY; resource entity | Container App `ca-anboahmdemo-playground`. | Healthy with a replica and accepted request-failure thresholds. | S_001; S_004 confirms `Replicas` and `Requests` metrics; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_PLAY_SERVICE; system component | `ca-anboahmdemo-playground-mcp`. | Conversation service request handling. | S_001 service tag and Cosmos/model environment variable names. | G_PLAY_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_PLAY_MCP; resource entity | Container App `ca-anboahmdemo-playground-mcp`. | Healthy with a replica and accepted request-failure thresholds. | S_001; S_004 confirms `Replicas` and `Requests` metrics; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_PLAY_DATA; system component | Cosmos DB database `playground`. | Conversation records can be read and written. | S_001 `COSMOS_ENDPOINT`, database and container definitions. | G_METRICS_LIVE, G_PLAY_FLOW | Pending detailed intent. | new |
| M_AHMDEMO; R_COSMOS; resource entity | Cosmos DB account `cosmos-anboahmdemo-iqub3z72xhlxs`, database `playground`, containers `players`, `runs`, `tables`. | Failed database requests stay within the accepted initial threshold. | S_001; S_004 documents request metrics and status-code dimensions; S_006 accepted thresholds. | G_METRICS_LIVE | Accepted for planning; live metrics need verification. | new |
| M_AHMDEMO; E_PLAY_MODEL; system component | AI Services model deployment. | Model requests succeed within the accepted failure threshold; no latency target supplied. | S_001 Playground endpoint/deployment settings; exact runtime mapping is unverified; S_006 accepted the failure threshold. | G_MODEL_TELEMETRY | Accepted for planning; runtime mapping needs verification. | new |
| M_AHMDEMO; R_PLAY_AI; resource entity | AI Services account `aif-anboahmdemo-iqub3z72xhlxs`, deployment `gpt-54-mini`. | Model availability; no latency target supplied. | S_001; S_004 documents Azure OpenAI availability and latency metrics; S_006 accepted thresholds. | G_MODEL_TELEMETRY | Accepted for planning; live metrics need verification. | new |

## Signals

| Signal | Entity | Kind and data source | Measurement | Degraded and unhealthy rule | Sources or gap | Verification | Status |
|--------|--------|----------------------|-------------|-----------------------------|----------------|--------------|--------|
| SIG_WEB_AVAIL | E_WEB | Log Analytics KQL on workspace `law-anboahmdemo`, through Application Insights `appi-anboahmdemo`. | `AppAvailabilityResults \| where TimeGenerated >= ago(1h) and Name == "wt-anboahmdemo-home" \| summarize Samples=count(), FailedPercent=100.0*countif(Success == false)/count() \| where Samples > 0 \| project Value=FailedPercent`; test is GET `/`, 300-second frequency, three locations. | User-confirmed by S_006: Degraded `> 1%`; Unhealthy `> 5%` over one hour. No rows should remain Unknown. | S_001, S_005, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_MCP_AVAIL | E_MCP | Log Analytics KQL on workspace `law-anboahmdemo`, through Application Insights `appi-anboahmdemo`. | `AppAvailabilityResults \| where TimeGenerated >= ago(1h) and Name == "wt-anboahmdemo-mcp" \| summarize Samples=count(), FailedPercent=100.0*countif(Success == false)/count() \| where Samples > 0 \| project Value=FailedPercent`; test is GET `/health`, 300-second frequency, three locations. | User-confirmed by S_006: Degraded `> 1%`; Unhealthy `> 5%` over one hour. No rows should remain Unknown. | S_001, S_005, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_WEB_REPLICAS | R_WEB | Azure resource metric on `Microsoft.App/containerapps`. | `Replicas`, Minimum, PT1M. | User accepted by S_006: Unhealthy when zero replicas persist through the evaluation window; no degraded threshold. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_WEB_5XX | R_WEB | Azure resource metric on `Microsoft.App/containerapps`. | `Requests`, Total, PT1M; `statusCodeCategory=5xx`. | User accepted by S_006: Degraded above 0 and Unhealthy above 5 failures per 5 minutes. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_MCP_REPLICAS | R_WEB_MCP, R_MCP | Azure resource metric on `Microsoft.App/containerapps`. | `Replicas`, Minimum, PT1M. | User accepted by S_006: Unhealthy when zero replicas persist through the evaluation window; no degraded threshold. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_MCP_5XX | R_WEB_MCP, R_MCP | Azure resource metric on `Microsoft.App/containerapps`. | `Requests`, Total, PT1M; `statusCodeCategory=5xx`. | User accepted by S_006: Degraded above 0 and Unhealthy above 5 failures per 5 minutes. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_BLOB_AVAIL | R_WEB_BLOB | Azure resource metric on `Microsoft.Storage/storageAccounts`. | `Availability`, Average, PT1M. | User accepted by S_006: Degraded below 99.9%; Unhealthy below 99%. | S_001, S_004, S_006, G_SESSION_TELEMETRY, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_PLAY_REPLICAS | R_PLAY | Azure resource metric on `Microsoft.App/containerapps`. | `Replicas`, Minimum, PT1M. | User accepted by S_006: Unhealthy when zero replicas persist through the evaluation window; no degraded threshold. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_PLAY_5XX | R_PLAY | Azure resource metric on `Microsoft.App/containerapps`. | `Requests`, Total, PT1M; `statusCodeCategory=5xx`. | User accepted by S_006: Degraded above 0 and Unhealthy above 5 failures per 5 minutes. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_PLAY_MCP_REPLICAS | R_PLAY_MCP | Azure resource metric on `Microsoft.App/containerapps`. | `Replicas`, Minimum, PT1M. | User accepted by S_006: Unhealthy when zero replicas persist through the evaluation window; no degraded threshold. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_PLAY_MCP_5XX | R_PLAY_MCP | Azure resource metric on `Microsoft.App/containerapps`. | `Requests`, Total, PT1M; `statusCodeCategory=5xx`. | User accepted by S_006: Degraded above 0 and Unhealthy above 5 failures per 5 minutes. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_COSMOS_429 | R_COSMOS | Azure resource metric on `Microsoft.DocumentDB/databaseAccounts`. | `TotalRequestsPreview`, Count, PT1M; filter database `playground` and failed status codes (429 or 5xx). | User accepted by S_006: Degraded above 0 and Unhealthy above 5 failures per 5 minutes. Metric is preview. | S_001, S_004, S_006, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_WEB_AI | R_WEB_AI | Azure resource metric on `Microsoft.CognitiveServices/accounts`. | `AzureOpenAIAvailabilityRate`, Average, PT1M; filter model deployment `gpt-54-mini`. | User accepted by S_006: Degraded below 99%; Unhealthy below 95%. | S_001, S_004, S_006, G_MODEL_TELEMETRY, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |
| SIG_PLAY_AI | R_PLAY_AI | Azure resource metric on `Microsoft.CognitiveServices/accounts`. | `AzureOpenAIAvailabilityRate`, Average, PT1M; filter model deployment `gpt-54-mini`. | User accepted by S_006: Degraded below 99%; Unhealthy below 95%. | S_001, S_004, S_006, G_MODEL_TELEMETRY, G_METRICS_LIVE | Not queried: target subscription read denied (S_007). | problem: blocked by G_AZURE_ACCESS |

## Gaps and open decisions

| Gap or conflict | Category | Affected items | Known evidence and alternatives | Required resolution and owner | Status |
|-----------------|----------|----------------|--------------------------------|-------------------------------|--------|
| G_SCOPE: Confirm the live deployment and exact resource IDs. | research/lookup | M_AHMDEMO and all resource entities | S_001 contains an ARM template and resource-group association, but deployment time and current state are unavailable. Live lookup failed (S_007). | Resolve the access issue in G_AZURE_ACCESS, then query the intended deployment and resolve full IDs. | problem: blocked by G_AZURE_ACCESS |
| G_AZURE_ACCESS: The Azure MCP identity cannot read the target subscription. | user input | Resource discovery, existing model check, signal verification, and deployment | Both `group_resource_list` and `monitor_healthmodels_list` returned 403 for `Microsoft.Resources/subscriptions/read` (S_007). No Azure writes were attempted. | Ensure the Azure MCP identity has access to read the target subscription and resource group, then rerun the build checks; user/operator. | problem: 403 AuthorizationFailed |
| G_OWNER: Model owner is unknown. | user input | M_AHMDEMO, alerts | No owner or team appears in the supplied evidence. | Name the team or person accountable for this model; user. | new |
| G_WEB_FLOW: Exact web user actions and success criteria are unconfirmed. | research/lookup | E_WEB, E_WEB_UI, E_WEB_TOOLS, E_WEB_MODEL, E_WEB_SESSIONS | ARM environment settings and `/` test establish configured components, not successful end-to-end behavior. | Inspect application routes and runtime traces; owner/operator. | new |
| G_MCP_FLOW: MCP tool-call behavior is unconfirmed. | research/lookup | E_MCP, E_MCP_HANDLER | `/health` is configured, but it does not prove that a real tool call works. | Inspect tool-call telemetry and run a representative permitted request; owner/operator. | new |
| G_PLAY_FLOW: Playground conversation completion criteria are unconfirmed. | research/lookup | E_PLAY and child entities | ARM names the UI, service, Cosmos database, and model settings; application behavior is not present in the supplied repository. | Inspect application flow and telemetry; owner/operator. | new |
| G_OBJECTIVES: Flow objectives are not supplied. | user input | E_WEB, E_MCP, E_PLAY | User accepted 99.9% for each flow; S_006 records the values. | Resolved by S_006. | done (S_006) |
| G_FAILURES: User-acceptable failure rates are not supplied. | user input | E_WEB, E_MCP, E_PLAY and their signals | User accepted 1% Degraded and 5% Unhealthy over one hour for each flow; S_006 records the values. | Resolved by S_006. | done (S_006) |
| G_METRIC_THRESHOLDS: Technical metric thresholds are starting assumptions. | assumption | Container Apps, Cosmos DB, Storage, and AI Services signals | User accepted all resource-signal thresholds in the Signals table as initial values; they still need live verification. | Decision resolved by S_006; verify behavior under G_METRICS_LIVE. | done (S_006) |
| G_PLAY_TEST: No end-to-end Playground availability test is present in the ARM export. | user input | E_PLAY and its components | User approved adding a test (S_006). Existing tests cover only the web root and MCP `/health`; no Playground test has been configured or verified. Azure access is blocked (S_007). | Resolve G_AZURE_ACCESS, then add and verify a Playground conversation test. | problem: blocked by G_AZURE_ACCESS |
| G_PLAY_TEST_COVERAGE: Web and MCP tests cover only one GET endpoint each. | research/lookup | E_WEB, E_MCP | S_001 provides the endpoint, three locations, 300-second frequency, and 30-second timeout. | Verify that these checks represent the required user outcomes; owner/operator. | new |
| G_METRICS_LIVE: Metric and query availability has not been verified against live data. | research/lookup | All resource signals | S_004 documents candidate metrics. The export does not prove they are emitted, dimension values match, or data is present; live reads are blocked (S_007). | Resolve G_AZURE_ACCESS, then query each signal against the selected deployment. | problem: blocked by G_AZURE_ACCESS |
| G_MODEL_TELEMETRY: Model metric support and the Playground endpoint mapping are unconfirmed. | research/lookup | R_WEB_AI, R_PLAY_AI | ARM deploys `gpt-54-mini`; web and Playground settings point to model endpoints, but runtime metric dimensions and endpoint identity are not checked. Live lookup is blocked (S_007). | Resolve G_AZURE_ACCESS, then verify model metrics and endpoint dimensions. | problem: blocked by G_AZURE_ACCESS |
| G_SESSION_TELEMETRY: Session storage success is not measured end to end. | research/lookup | E_WEB_SESSIONS, R_WEB_BLOB | The web app has a session-container URL and the storage container is defined; no application-level session evidence was supplied. Live lookup is blocked (S_007). | Resolve G_AZURE_ACCESS, then inspect App Insights traces or add a user-approved session check. | problem: blocked by G_AZURE_ACCESS |
| G_ALERT_LOOKUP: Existing live alerts were not inspected. | research/lookup | A_USER_FLOWS | No alert rules appear in S_001; live alert lookup failed (S_007). | Resolve G_AZURE_ACCESS, then inspect alert rules in `rg-anboahmdemo` before proposing duplicates. | problem: blocked by G_AZURE_ACCESS |
| G_ALERT_SCOPE: Alert placement is not confirmed. | user input | A_USER_FLOWS | User confirmed alerts on E_WEB, E_MCP, and E_PLAY when Degraded or Unhealthy; S_006 records the choice. | Resolved by S_006. | done (S_006) |
| G_ALERT_SEVERITY: Alert severity is not confirmed. | user input | A_USER_FLOWS | User confirmed severity 3 (Informational); S_006 records the choice. | Resolved by S_006. | done (S_006) |
| G_ALERT_RECIPIENT: Notification recipients are unknown. | user input | A_USER_FLOWS | No action group or routing choice is present in the supplied ARM excerpt. | Name the recipient/team or action group; answer Q_ALERT_RECIPIENT; user. | new |

## Intent acceptance

| Concrete intent and affected models/entities | State | Attributable user acceptance/reference | Status |
|---------------------------------------------|-------|----------------------------------------|--------|
| Include the web experience, MCP service calls, and Playground conversations in the candidate model scope. | Accepted scope; detailed runtime behavior and signal verification remain pending. | User confirmation S_002, recorded in the user input table. | done |
| Apply all proposed objectives, flow thresholds, resource-signal thresholds, Playground test decision, alert placement, and severity to M_AHMDEMO. | Accepted for planning. The Playground test, alert recipient, model owner, and live signal verification remain open; this is not deployment approval. | User confirmation S_006, recorded in the user input table. | done |
