# Health Model for Azure Health Model Demo

## What does health mean for my workload?

- The Health Pulse home page and MCP health endpoint respond with the expected status from the configured test locations.
- This draft checks endpoint availability only. It does not yet show that users can complete agent tasks or Playground conversations.

## User flows

| User flow | What users do | Depends on | Signals | Health target | Alert |
|---|---|---|---|---|---|
| Reach Health Pulse home page | Open the home page | Health Pulse web endpoint | Failed synthetic checks of `/` | 99.9% (assumed) | Proposed on Unhealthy; confirmation and recipient pending |
| Reach MCP health endpoint | Check whether MCP responds | MCP health endpoint | Failed synthetic checks of `/health` | 99.9% (assumed) | Proposed on Unhealthy; confirmation and recipient pending |

**Not modelled yet:** agent-backed health-model tasks, the Playground experience, and its Cosmos DB, Storage, Event Hubs, and AI dependencies. These resources appear in the deployment, but the template does not establish which user outcomes depend on them.

## Diagram

```mermaid
flowchart TB
    ROOT["Azure Health Model Demo"]
    HOME["Reach Health Pulse home page<br/>99.9% target (assumed)"]
    MCP["Reach MCP health endpoint<br/>99.9% target (assumed)"]
    HOME_COMPONENT["Health Pulse web endpoint"]
    MCP_COMPONENT["MCP health endpoint"]
    WEB["Container App: ca-anboahmdemo-web"]
    MCP_APP["Container App: ca-anboahmdemo-mcp"]
    HOME_SIGNAL["Home check failures<br/>15-minute window (assumed)"]
    MCP_SIGNAL["MCP check failures<br/>15-minute window (assumed)"]
    ROOT --> HOME
    ROOT --> MCP
    HOME --> HOME_COMPONENT --> WEB
    MCP --> MCP_COMPONENT --> MCP_APP
    WEB -.-> HOME_SIGNAL
    MCP_APP -.-> MCP_SIGNAL
```

The two checks run every five minutes from three locations and expect HTTP 200. A failure in one path affects that path and the model root; the other path remains independent.

## What happens when something breaks

| If this happens | The model shows | Alert |
|---|---|---|
| More than 30% of home-page checks fail in 15 minutes (assumed) | The web app, its endpoint component, the home-page flow, and the model root become Unhealthy. The MCP flow is unaffected. | Only if the proposed home-page alert is confirmed |
| More than 30% of MCP health checks fail in 15 minutes (assumed) | The MCP app, its endpoint component, the MCP flow, and the model root become Unhealthy. The home-page flow is unaffected. | Only if the proposed MCP alert is confirmed |

## Assumptions

- Each flow starts with a 99.9% health target over 30 days.
- More than 10% failed checks is Degraded; more than 30% is Unhealthy in a 15-minute window. These values need confirmation.
- The model root takes the worst state of its child flows.
- Alerts are proposed for Unhealthy only; placement, severity, and recipients need confirmation.

## What to do next?

- Which user outcomes should this model cover: the home page, MCP, agent tasks, the Playground, or something else?
- What availability target should the home-page flow meet?
- What availability target should the MCP health flow meet?

Answer the remaining decisions in `request_for_answers.json`. After the scope and signals are confirmed, verify live data before building the model.