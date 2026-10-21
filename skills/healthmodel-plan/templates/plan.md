# Health Model for <workload or project name>

## What does health mean for my workload?
<!-- Ask the user or come up with a simple sentence on what health means. Instead of longer sentences, is also fine to use bullet points. 
E.g. for a global AI chat application it could be
- The service is responsive and available to users worldwide.
- User messages are processed correctly and in a timely manner.
- System dependencies, such as databases and APIs, are functioning as expected.
-->

## Diagram

<!-- Show a conceptionally complete diagram with easy to read and understand entities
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
        SIG_CACHE["Cache availability check<br/>External health report<br/>Healthy / Degraded / Unhealthy"]:::signal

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

Read top to bottom: solid arrows mean **depends on**; dotted arrows connect resources to their **health signals**. Dependencies use **WorstOf**: the worst dependency health rolls up, subject to each entity's impact setting. The optional cache has **Limited** impact, so its failure cannot make the catalog unhealthy. Targets and thresholds are illustrative.


## What to do next?
<!-- - this is content for the user
- you can tell him to call e.g. the build skill after reviewing the plan
- if there's a lot of gaps in the modelspec, you can tell him what is missing 
- use simple language and bullet points-->