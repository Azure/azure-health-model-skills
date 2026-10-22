# Health Model for <workload or project name>

## What does health mean for my workload?
<!-- Ask the user or come up with a simple sentence on what health means. Instead of longer sentences, is also fine to use bullet points. 
E.g. for a global AI chat application it could be
- The service is responsive and available to users worldwide.
- User messages are processed correctly and in a timely manner.
- System dependencies, such as databases and APIs, are functioning as expected.
-->

## User flows
<!-- - every user flow the model covers, so the user can check nothing is missing
- each flow lists what it depends on and the signals that cover it; a flow without signals would show Unknown
- mark values that are assumptions (defaults you chose) with "(assumed)"; numbers the user gave are not assumptions
- list optional features that are off in this deployment under "Not modelled", so the user can ask to add them -->

| User flow | What users do | Depends on | Signals | Health target | Alert |
|-----------|---------------|------------|---------|---------------|-------|
| Browse products | Find and view products | Product catalog: API, database, optional cache | Failed web requests, database CPU, cache server load | 99.9% (assumed) | None |
| Complete a purchase | Pay and get an order confirmation | Save orders: API, database | Failed web requests, database CPU | 99.95% | When degraded or unhealthy |

**Not modelled:** product reviews (turned off in this deployment).

## Diagram

<!-- Show a conceptionally complete diagram with easy to read and understand entities
- write for someone who doesn't know health models: plain names in the labels, no IDs (they stay in the modelspec), no jargon
- user and system flows are virtual entities on top, Azure resources with their signals underneath; the same resource can appear under several flows with the signals that matter for that flow
- use colors if possible
- use swimlanes if available
- add important concepts like limited impact or custom rollup types

You can provide multiple diagrams showcasing how the model will be helpful to the user
 -->

```mermaid
flowchart TB
    subgraph M_STORE["Storefront health model (illustrative)"]
        direction TB
        XX_ROOT["Storefront<br/>Health target: 99.9%"]:::model

        XX_BROWSE["Browse products<br/>Health target: 99.9%"]:::journey
        XX_CHECKOUT["Complete a purchase<br/>Health target: 99.95%<br/>Alert when degraded or unhealthy"]:::journey

        XX_CATALOG["Show the product catalog<br/>Health target: 99.9%"]:::system
        XX_ORDER["Save customer orders<br/>Health target: 99.95%<br/>Alert when unhealthy"]:::system

        XX_API["Storefront API<br/>Azure App Service<br/>Standard impact"]:::resource
        XX_SQL["Product and order database<br/>Azure SQL<br/>Standard impact"]:::resource
        XX_CACHE["Optional product cache<br/>Limited impact<br/>Falls back to the database"]:::optional

        SIG_HTTP["Failed web requests (HTTP 5xx)<br/>Total over 5 minutes<br/>Degraded above 5<br/>Unhealthy above 20"]:::signal
        SIG_CPU["Database CPU usage<br/>Average over 5 minutes<br/>Degraded above 80%<br/>Unhealthy above 95%"]:::signal
        SIG_CACHE["Cache server load<br/>Maximum over 5 minutes<br/>Degraded above 80%<br/>Unhealthy above 95%"]:::signal

        XX_ROOT --> XX_BROWSE & XX_CHECKOUT
        XX_BROWSE --> XX_CATALOG
        XX_CHECKOUT --> XX_ORDER
        XX_CATALOG --> XX_API & XX_SQL & XX_CACHE
        XX_ORDER --> XX_API & XX_SQL
        XX_API -.-> SIG_HTTP
        XX_SQL -.-> SIG_CPU
        XX_CACHE -.-> SIG_CACHE
    end

    classDef model fill:#164e63,stroke:#0891b2,color:#ffffff,stroke-width:2px
    classDef journey fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef system fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef resource fill:#f1f5f9,stroke:#64748b,color:#0f172a
    classDef optional fill:#fff7ed,stroke:#c2410c,color:#7c2d12,stroke-dasharray:5 3
    classDef signal fill:#fef3c7,stroke:#b45309,color:#78350f

    style M_STORE fill:transparent,stroke:#94a3b8
```

**Colors:** green = customer journeys; blue = application flows; gray = required resources; orange with a dashed border = optional cache; amber = health signals.

Read top to bottom: solid arrows mean **depends on**; dotted arrows connect resources to their **health signals**. Each part takes the worst health of what it depends on. The optional cache has **limited impact**: when it fails, the catalog is at most degraded, never unhealthy. Targets and thresholds are illustrative.

## What happens when something breaks
<!-- 2-4 realistic failure scenarios for this workload, so the user sees what the model will show and who gets alerted. Use only names shown in the diagram above, and list every entity whose state changes, including other flows sharing the failed dependency and the root. -->

| If this happens | The model shows | Alert |
|-----------------|-----------------|-------|
| The database is overloaded (CPU above 95%) | Product and order database, Show the product catalog, Save customer orders, Browse products, Complete a purchase and Storefront turn **Unhealthy** | Purchase alert fires |
| The product cache is overloaded (server load above 95%) | Optional product cache turns **Unhealthy**; Show the product catalog, Browse products and Storefront only **Degraded** (limited impact) | None |
| The API returns more than 5 errors in 5 minutes | Storefront API, Show the product catalog, Save customer orders, both journeys and Storefront turn **Degraded** | Purchase alert fires |

## Assumptions
<!-- defaults you chose where no source said anything, one short line each, so the user can correct them quickly -->

- Browsing has the same 99.9% health target as the whole storefront.
- Thresholds for failed requests and database CPU are common starting values, to tune after a week of real data.

## What to do next?
<!-- - this is content for the user
- you can tell him to call e.g. the build skill after reviewing the plan
- if there's a lot of gaps in the modelspec, you can tell him what is missing 
- use simple language and bullet points-->