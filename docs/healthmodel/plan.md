# Health Model for Azure Health Model Demo

## What does health mean for my workload?

- The web experience, MCP service, and Playground work for their users.
- Their backing services can handle requests and preserve the data each flow needs.

## User flows

| User flow | What users do | Depends on | Signals | Health target | Alert |
|-----------|---------------|------------|---------|---------------|-------|
| Use the web experience | Open and use the web app | Web interface, Agent and tool access, Model responses, Saved sessions | Web availability check, failed requests, model availability, storage availability | 99.9% (confirmed) | Degraded or Unhealthy, severity 3 |
| Call the MCP service | Connect to the MCP endpoint and call tools | Azure tool routing | MCP health check, failed requests, running replicas | 99.9% (confirmed) | Degraded or Unhealthy, severity 3 |
| Use Playground conversations | Send a conversation and save its records | Playground interface, Conversation service, Conversation records, Model responses | Full-conversation check (approved, not configured), failed requests, running replicas, failed database requests, model availability | 99.9% (confirmed) | Degraded or Unhealthy, severity 3 |

**Not modelled:** image registry, virtual network, private endpoints, managed identities, diagnostic event routing, and the Container Apps environment. They support deployment or operations, but the export does not show a separate user outcome for them.

## Diagram

```mermaid
flowchart TB
    ROOT["Azure Health Model Demo"]
    WEB["Use the web experience<br/>Target: 99.9%"]
    MCP["Call the MCP service<br/>Target: 99.9%"]
    PLAY["Use Playground conversations<br/>Target: 99.9%"]

    WEB_UI["Web interface"]
    WEB_APP["Container Apps: ca-anboahmdemo-web"]
    WEB_TOOLS["Agent and tool access"]
    WEB_MCP["Container Apps: ca-anboahmdemo-mcp"]
    WEB_MODEL["Model responses"]
    WEB_AI["Azure AI Services: aif-anboahmdemo-iqub3z72xhlxs<br/>gpt-54-mini"]
    WEB_SESSIONS["Saved sessions"]
    WEB_BLOB["Storage: stahmiqub3z72xhlxs / sessions"]

    MCP_ROUTING["Azure tool routing"]
    MCP_APP["Container Apps: ca-anboahmdemo-mcp"]

    PLAY_UI["Playground interface"]
    PLAY_APP["Container Apps: ca-anboahmdemo-playground"]
    PLAY_SERVICE["Conversation service"]
    PLAY_MCP["Container Apps: ca-anboahmdemo-playground-mcp"]
    PLAY_DATA["Conversation records"]
    COSMOS["Cosmos DB: cosmos-anboahmdemo-iqub3z72xhlxs / playground"]
    PLAY_MODEL["Model responses"]
    PLAY_AI["Azure AI Services: aif-anboahmdemo-iqub3z72xhlxs<br/>gpt-54-mini"]

    WEB_CHECK["Web availability check"]
    MCP_CHECK["MCP health check"]
    APP_METRICS["Container app requests and replica count"]
    BLOB_METRIC["Blob availability"]
    COSMOS_METRIC["Failed database requests"]
    AI_METRIC["Model availability"]

    ROOT --> WEB & MCP & PLAY
    WEB --> WEB_UI & WEB_TOOLS & WEB_MODEL & WEB_SESSIONS
    WEB_UI --> WEB_APP
    WEB_TOOLS --> WEB_MCP
    WEB_MODEL --> WEB_AI
    WEB_SESSIONS --> WEB_BLOB
    MCP --> MCP_ROUTING
    MCP_ROUTING --> MCP_APP
    PLAY --> PLAY_UI & PLAY_SERVICE & PLAY_DATA & PLAY_MODEL
    PLAY_UI --> PLAY_APP
    PLAY_SERVICE --> PLAY_MCP
    PLAY_DATA --> COSMOS
    PLAY_MODEL --> PLAY_AI

    WEB -.-> WEB_CHECK
    MCP -.-> MCP_CHECK
    WEB_APP & WEB_MCP & MCP_APP & PLAY_APP & PLAY_MCP -.-> APP_METRICS
    WEB_BLOB -.-> BLOB_METRIC
    COSMOS -.-> COSMOS_METRIC
    WEB_AI & PLAY_AI -.-> AI_METRIC

    classDef model fill:#164e63,stroke:#0891b2,color:#ffffff,stroke-width:2px
    classDef journey fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef system fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef resource fill:#f1f5f9,stroke:#64748b,color:#0f172a
    classDef signal fill:#fef3c7,stroke:#b45309,color:#78350f
    class ROOT model
    class WEB,MCP,PLAY journey
    class WEB_UI,WEB_TOOLS,WEB_MODEL,WEB_SESSIONS,MCP_ROUTING,PLAY_UI,PLAY_SERVICE,PLAY_DATA,PLAY_MODEL system
    class WEB_APP,WEB_MCP,WEB_AI,WEB_BLOB,MCP_APP,PLAY_APP,PLAY_MCP,COSMOS,PLAY_AI resource
    class WEB_CHECK,MCP_CHECK,APP_METRICS,BLOB_METRIC,COSMOS_METRIC,AI_METRIC signal
```

**Colors:** green = user flows; blue = system components; gray = Azure resources; amber = health signals.

## What happens when something breaks

| If this happens | The model shows | Alert |
|-----------------|-----------------|-------|
| All locations fail the web availability check | The web experience and Azure Health Model Demo turn **Unhealthy**. | Web-flow alert, severity 3 |
| The MCP check fails and its request signal crosses the unhealthy threshold | Both `Container Apps: ca-anboahmdemo-mcp` entities, Agent and tool access, Azure tool routing, Use the web experience, Call the MCP service, and Azure Health Model Demo turn **Unhealthy**. | Web and MCP alerts, severity 3 |
| The conversation store stops accepting Playground requests | `Cosmos DB: cosmos-anboahmdemo-iqub3z72xhlxs / playground`, Conversation records, Use Playground conversations, and Azure Health Model Demo turn **Unhealthy**. The other flows are unchanged. | Playground alert, severity 3 |

## Assumptions

- The user confirmed 99.9% targets and the proposed flow thresholds.
- Resource-metric thresholds and severity 3 alerts are accepted starting values; live signal data has not been checked.
- A full Playground conversation test is approved but still needs to be added and verified.

## What to do next?

- Which team owns this health model?
- Who should receive alerts for these flows?

Check the existing Azure alert rules and verify all signals against the live deployment. Then use `healthmodel-build` to add the Playground test and deploy only after approving the exact change.
