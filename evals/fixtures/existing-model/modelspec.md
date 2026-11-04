# Health model modelspec: internal RAG chat

## modelspec CONCEPT
<!--
- this modelspec should be looked at like code and transparently represent the reasoning and decisions made.
- the main authoring of the modelspec is done in the planning phase; healthmodel-build updates Verification and Status.
- Status values: `new`, `done`, `problem: <reason>`.
- Every managed item has a stable ID. Entity rows also name the entity resource (the child name in Azure).
- Keep the entities the plan reuses: deleting an entity loses its health history. -->

## What does health mean for my workload?

- Employees can ask questions and get answers grounded in the company documents, with links to the sources.
- New and changed documents reach the search index, so answers stay current.
- Healthy means the supporting Azure services work and nothing fails. Unknown means there's no data, not zero failures.

## Health modelling strategy

| Model Name | Purpose and platform/workload role | Owner and team/organizational/legal boundary | Tenant, subscription and resource scope | Sources or gap | Status |
|----------------|------------------------------------|---------------------------------------------|-----------------------------------------|----------------------|--------|
| M_RAG; existing model `/subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.CloudHealth/healthmodels/${MODEL}` in ${LOCATION} | Health of the chat and the document update for the internal RAG chat; reuse the existing model, don't create a new one | App team; no other team's model referenced | Subscription `${SUBSCRIPTION}`, resource group `${RESOURCE_GROUP}` | S01, S02 | new |

### Resource bindings

| ID | Exact resource ID | Role | Status |
|---|---|---|---|
| R_APP | /subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.App/containerApps/${APP} | Backend: chat API and citation download | done |
| R_OPENAI | /subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.CognitiveServices/accounts/${OPENAI} | Chat answers and embeddings | done |
| R_SEARCH | /subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Search/searchServices/${SEARCH} | Retrieval and indexing | done |
| R_STORAGE | /subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.Storage/storageAccounts/${STORAGE} | Source documents and citations | done |
| R_DI | /subscriptions/${SUBSCRIPTION}/resourceGroups/${RESOURCE_GROUP}/providers/Microsoft.CognitiveServices/accounts/${DI} | Text extraction during ingestion | done |

## High-level health model diagram

```mermaid
flowchart TB
    E_ROOT["E_ROOT: Internal RAG chat"]
    F_ASK["F_ASK: Ask questions<br/>Alert: Unhealthy, Sev1"]
    F_KNOW["F_KNOW: Update knowledge<br/>Alert: Unhealthy, Sev3"]
    C_ASK_API["C_ASK_API: Serve chat"]
    C_ASK_ANSWER["C_ASK_ANSWER: Write answers"]
    C_ASK_SEARCH["C_ASK_SEARCH: Find passages"]
    C_ASK_FILES["C_ASK_FILES: Serve source files"]
    C_KNOW_EXTRACT["C_KNOW_EXTRACT: Extract text"]
    C_KNOW_EMBED["C_KNOW_EMBED: Create embeddings"]
    C_KNOW_INDEX["C_KNOW_INDEX: Publish to index"]
    C_KNOW_STORE["C_KNOW_STORE: Store documents"]
    A_ASK_APP["A_ASK_APP: Container Apps: ${APP} (chat)"]
    A_ASK_OPENAI["A_ASK_OPENAI: Azure OpenAI: ${OPENAI} (chat)"]
    A_ASK_SEARCH["A_ASK_SEARCH: AI Search: ${SEARCH} (retrieval)"]
    A_ASK_STORAGE["A_ASK_STORAGE: Storage: ${STORAGE} (citations)"]
    A_KNOW_DI["A_KNOW_DI: Document Intelligence: ${DI}"]
    A_KNOW_OPENAI["A_KNOW_OPENAI: Azure OpenAI: ${OPENAI} (embeddings)"]
    A_KNOW_SEARCH["A_KNOW_SEARCH: AI Search: ${SEARCH} (indexing)"]
    A_KNOW_STORAGE["A_KNOW_STORAGE: Storage: ${STORAGE} (source documents)"]
    E_ROOT --> F_ASK & F_KNOW
    F_ASK --> C_ASK_API & C_ASK_ANSWER & C_ASK_SEARCH & C_ASK_FILES
    F_KNOW --> C_KNOW_EXTRACT & C_KNOW_EMBED & C_KNOW_INDEX & C_KNOW_STORE
    C_ASK_API --> A_ASK_APP
    C_ASK_ANSWER --> A_ASK_OPENAI
    C_ASK_SEARCH --> A_ASK_SEARCH
    C_ASK_FILES --> A_ASK_STORAGE
    C_KNOW_EXTRACT --> A_KNOW_DI
    C_KNOW_EMBED --> A_KNOW_OPENAI
    C_KNOW_INDEX --> A_KNOW_SEARCH
    C_KNOW_STORE --> A_KNOW_STORAGE
    D_RESTARTS["D_RESTARTS: container restarts / 5m; degraded >0, unhealthy >2"]
    D_ERRORS["D_ERRORS: failed calls / 5m; degraded >5, unhealthy >20"]
    D_INDEX["D_INDEX: index storage used; degraded >10 GiB, unhealthy >14 GiB"]
    D_CAPACITY["D_CAPACITY: used capacity / 1h; degraded >1 TiB, unhealthy >2 TiB"]
    A_ASK_APP -.-> D_RESTARTS
    A_ASK_OPENAI & A_KNOW_OPENAI & A_KNOW_DI -.-> D_ERRORS
    A_ASK_SEARCH & A_KNOW_SEARCH -.-> D_INDEX
    A_ASK_STORAGE & A_KNOW_STORAGE -.-> D_CAPACITY
```

- Every entity except E_ROOT has exactly one parent, defined by the diagram and the entity table.
- All dependency rollups `WorstOf`, all impacts `Standard`.
- Resource entities that point at the same Azure resource are separate entities, one per flow.
- D_* nodes are reusable signal definitions, not entities.

## User concerns and priorities

| Concern or priority | User impact and service expectations | Sources or gap | Status |
|---------------------|--------------------------------------|----------------|--------|
| Reuse the existing model | Keep the model, its identity and the history of the entities it already has | S02 | new |
| Answers first | A broken chat is urgent; late document updates can wait until the next working day | S01 | new |

## User flows

| Flow | User outcome and steps | Health objective | Dependencies and resources | Sources or gap | Status |
|------|------------------------|------------------|----------------------------|----------------|--------|
| F_ASK: Ask questions | Ask a question, get a grounded answer, open the cited source | Answers arrive without errors; unhealthy alert Sev1 | C_ASK_API/R_APP; C_ASK_ANSWER/R_OPENAI; C_ASK_SEARCH/R_SEARCH; C_ASK_FILES/R_STORAGE | S01, S03 | new |
| F_KNOW: Update knowledge | Upload documents; text is extracted, embedded and indexed | Documents reach the index; unhealthy alert Sev3 | C_KNOW_EXTRACT/R_DI; C_KNOW_EMBED/R_OPENAI; C_KNOW_INDEX/R_SEARCH; C_KNOW_STORE/R_STORAGE | S01, S03 | new |

## System flows

| Flow | System interactions | Health objective | Dependencies and resources | Sources or gap | Status |
|------|---------------------|------------------|----------------------------|----------------|--------|
| C_ASK_API | Backend receives the question and streams the answer | Backend runs without restarts | A_ASK_APP, R_APP | S03 | new |
| C_ASK_ANSWER; C_KNOW_EMBED | Chat completion; embeddings for questions and documents | Calls succeed | A_ASK_OPENAI, A_KNOW_OPENAI, R_OPENAI | S03 | new |
| C_ASK_SEARCH; C_KNOW_INDEX | Hybrid retrieval; documents written to the index | Index has room to grow | A_ASK_SEARCH, A_KNOW_SEARCH, R_SEARCH | S03 | new |
| C_ASK_FILES; C_KNOW_STORE | Citations served from blob storage; uploaded documents stored | Account has room to grow | A_ASK_STORAGE, A_KNOW_STORAGE, R_STORAGE | S03 | new |
| C_KNOW_EXTRACT | Text and layout extraction | Calls succeed | A_KNOW_DI, R_DI | S03 | new |

## Alerts

| Alert | Confirmed placement and health objective | Existing rule and suitability | Sources, lookup coverage or gap | Status |
|-------|-----------------------------------------|-------------------------------|---------------------------------|--------|
| AL_ASK | F_ASK: Unhealthy, Sev1, "Users can't get answers to their questions"; no action groups | None needed | S02; G_ROUTING | new |
| AL_KNOW | F_KNOW: Unhealthy, Sev3, "New documents don't reach the index"; no action groups | None needed | S02; G_ROUTING | new |

## Shared source material

### S01: User request

- Evidence class: user-stated fact
- Original location/reference: planning conversation
- Precise locator and version: "plan a health model for our internal RAG chat; chat matters most, document updates can be late"
- Status: done

### S02: Existing model

- Evidence class: user-stated fact
- Original location/reference: planning conversation
- Precise locator and version: "we already clicked a health model together in the portal, reuse it and keep its history"; model `${MODEL}` in `${RESOURCE_GROUP}`
- Status: done

### S03: Code and infrastructure

- Evidence class: source fact
- Original location/reference: `app/backend`, `infra/main.bicep`, `azure.yaml`
- Precise locator and version: chat and ask routes, citation download from blob storage, ingestion with Document Intelligence, embeddings and Search
- Status: done

## User input and decisions

| Input or decision and affected items | Attribution and source | Input/decision date/time | Recorded at | Status |
|-------------------------------------|------------------------|--------------------------|-------------|--------|
| Reuse the existing model and its five entities | User, S02 | unavailable | unavailable | done |
| Two flows, four components each, one resource entity per component | Agent proposal, S03 | unavailable | unavailable | done |
| Alerts without notifications until someone owns them | User, S01 | unavailable | unavailable | done |

## Derived entity plan

<!-- Parent is authoritative for relationship creation. Entity resource names are binding: reuse them. -->

| Model and entity identity/role | Flows, resources and dependencies | Proposed health meaning and user impact | Supporting sources and short derivation | Evidence gaps or conflicts | Intent acceptance | Status |
|-------------------------------|-----------------------------------|-----------------------------------------|-----------------------------------------|----------------------------|-------------------|--------|
| E_ROOT; `${MODEL}`; root, display "Internal RAG chat" | Parent: none; children F_ASK, F_KNOW | Worst of both flows | S02 | none | accepted, S02 | new |
| F_ASK; `ask-questions`; user flow, icon UserFlow | Parent: E_ROOT; four C_ASK_* children | Users get answers | S01 | none | accepted, S01 | new |
| F_KNOW; `update-knowledge`; user flow, icon UserFlow | Parent: E_ROOT; four C_KNOW_* children | Documents reach the index | S01 | none | accepted, S01 | new |
| C_ASK_API; `42c61679-e351-49f5-8be5-14479f104ccb`; component, icon SystemComponent, display "Serve chat" | Parent: F_ASK; child A_ASK_APP | Backend serves chat | S03 | none | accepted, S02 | new |
| C_ASK_ANSWER; `write-answers`; component, icon SystemComponent | Parent: F_ASK; child A_ASK_OPENAI | Answers can be written | S03 | none | accepted | new |
| C_ASK_SEARCH; `find-passages`; component, icon SystemComponent | Parent: F_ASK; child A_ASK_SEARCH | Passages can be found | S03 | none | accepted | new |
| C_ASK_FILES; `serve-source-files`; component, icon SystemComponent | Parent: F_ASK; child A_ASK_STORAGE | Cited files can be opened | S03 | none | accepted | new |
| C_KNOW_EXTRACT; `extract-text`; component, icon SystemComponent | Parent: F_KNOW; child A_KNOW_DI | Text can be extracted | S03 | none | accepted | new |
| C_KNOW_EMBED; `create-embeddings`; component, icon SystemComponent | Parent: F_KNOW; child A_KNOW_OPENAI | Embeddings can be created | S03 | none | accepted | new |
| C_KNOW_INDEX; `publish-index`; component, icon SystemComponent, display "Publish to index" | Parent: F_KNOW; child A_KNOW_SEARCH | Index accepts documents | S03 | none | accepted | new |
| C_KNOW_STORE; `store-documents`; component, icon SystemComponent | Parent: F_KNOW; child A_KNOW_STORAGE | Uploads are stored | S03 | none | accepted | new |
| A_ASK_APP; `6da9116f-dc0f-4a49-abbf-03c72fef3f55`; Azure resource, R_APP | Parent: C_ASK_API; SIG_ASK_APP | Backend restarts | S03 | none | accepted, S02 | new |
| A_ASK_OPENAI; `b49a85c7-8adb-42fd-92f2-fa7d1263a5ab`; Azure resource, R_OPENAI | Parent: C_ASK_ANSWER; SIG_ASK_OPENAI | OpenAI failed calls | S03 | G_SHARED | accepted, S02 | new |
| A_ASK_SEARCH; `164e3efb-bbcc-48a8-83b3-3999d1cc397b`; Azure resource, R_SEARCH | Parent: C_ASK_SEARCH; SIG_ASK_SEARCH | Index room to grow | S03 | none | accepted, S02 | new |
| A_ASK_STORAGE; `storage-citations`; Azure resource, R_STORAGE | Parent: C_ASK_FILES; SIG_ASK_STORAGE | Account room to grow | S03 | none | accepted | new |
| A_KNOW_DI; `document-intelligence`; Azure resource, R_DI | Parent: C_KNOW_EXTRACT; SIG_KNOW_DI | Extraction failed calls | S03 | none | accepted | new |
| A_KNOW_OPENAI; `openai-embeddings`; Azure resource, R_OPENAI | Parent: C_KNOW_EMBED; SIG_KNOW_OPENAI | Same account, embedding path | S03 | G_SHARED | accepted | new |
| A_KNOW_SEARCH; `search-indexing`; Azure resource, R_SEARCH | Parent: C_KNOW_INDEX; SIG_KNOW_SEARCH | Same service, indexing path | S03 | none | accepted | new |
| A_KNOW_STORAGE; `740c13c0-a4bf-4100-b9cf-6e3449affec8`; Azure resource, R_STORAGE | Parent: C_KNOW_STORE; SIG_KNOW_STORAGE | Same account, upload path | S03 | none | accepted, S02 | new |

Resource entities have a display name like the diagram node, with the resource name filled in, and no icon.

### Preserve-history migration

| Stable plan ID | Existing entity name | Action | Status |
|---|---|---|---|
| E_ROOT | `${MODEL}` | Keep the root; set display name "Internal RAG chat" | new |
| A_ASK_OPENAI | `b49a85c7-8adb-42fd-92f2-fa7d1263a5ab` | Keep name and resource binding; reparent under C_ASK_ANSWER | new |
| C_ASK_API | `42c61679-e351-49f5-8be5-14479f104ccb` | Keep name; display name "Serve chat"; reparent under F_ASK | new |
| A_ASK_SEARCH | `164e3efb-bbcc-48a8-83b3-3999d1cc397b` | Keep name and resource binding; reparent under C_ASK_SEARCH | new |
| A_ASK_APP | `6da9116f-dc0f-4a49-abbf-03c72fef3f55` | Keep name and resource binding; reparent under C_ASK_API | new |
| A_KNOW_STORAGE | `740c13c0-a4bf-4100-b9cf-6e3449affec8` | Keep name and resource binding; reparent under C_KNOW_STORE | new |

## Signals

<!-- D_RESTARTS, D_ERRORS, D_INDEX and D_CAPACITY are reusable metric definitions named
`container-restarts`, `cognitive-errors`, `search-index-storage` and `storage-capacity`.
Each row is one assignment; the signal on the entity is named like its definition. -->

| Signal | Entity | Kind and data source | Measurement | Degraded and unhealthy rule | Sources or gap | Verification | Status |
|--------|--------|----------------------|-------------|-----------------------------|----------------|--------------|--------|
| SIG_ASK_APP; D_RESTARTS | A_ASK_APP | Azure resource metric; R_APP | `Microsoft.App/containerApps` `RestartCount`, Total, PT5M, refresh PT1M, Count | Degraded > 0; Unhealthy > 2 | S03; G_THRESHOLDS | not run | new |
| SIG_ASK_OPENAI; D_ERRORS | A_ASK_OPENAI | Azure resource metric; R_OPENAI | `Microsoft.CognitiveServices/accounts` `TotalErrors`, Total, PT5M, refresh PT1M, Count | Degraded > 5; Unhealthy > 20 | S03; G_THRESHOLDS | not run | new |
| SIG_KNOW_OPENAI; D_ERRORS | A_KNOW_OPENAI | Azure resource metric; R_OPENAI | Same definition | Degraded > 5; Unhealthy > 20 | S03; G_THRESHOLDS | not run | new |
| SIG_KNOW_DI; D_ERRORS | A_KNOW_DI | Azure resource metric; R_DI | Same definition | Degraded > 5; Unhealthy > 20 | S03; G_THRESHOLDS | not run | new |
| SIG_ASK_SEARCH; D_INDEX | A_ASK_SEARCH | Azure resource metric; R_SEARCH | `Microsoft.Search/searchServices` `IndexStorageUsage`, Average, PT5M, refresh PT1M, Bytes | Degraded > 10737418240 (10 GiB); Unhealthy > 15032385536 (14 GiB) | S03; G_THRESHOLDS | not run | new |
| SIG_KNOW_SEARCH; D_INDEX | A_KNOW_SEARCH | Azure resource metric; R_SEARCH | Same definition | Same | S03; G_THRESHOLDS | not run | new |
| SIG_ASK_STORAGE; D_CAPACITY | A_ASK_STORAGE | Azure resource metric; R_STORAGE | `Microsoft.Storage/storageAccounts` `UsedCapacity`, Average, PT1H, refresh PT5M, Bytes | Degraded > 1099511627776 (1 TiB); Unhealthy > 2199023255552 (2 TiB) | S03; G_THRESHOLDS | not run | new |
| SIG_KNOW_STORAGE; D_CAPACITY | A_KNOW_STORAGE | Azure resource metric; R_STORAGE | Same definition | Same | S03; G_THRESHOLDS | not run | new |

## Gaps and open decisions

| Gap or conflict | Category | Affected items | Known evidence and alternatives | Required resolution and owner | Status |
|-----------------|----------|----------------|--------------------------------|-------------------------------|--------|
| G_THRESHOLDS: starting thresholds | assumption | All signals | No sources; common starting values | Tune after a week of data | new |
| G_SHARED: one OpenAI account for chat and embeddings | assumption | A_ASK_OPENAI, A_KNOW_OPENAI | Account-level errors can't tell the deployments apart | Accept for now | new |
| G_ROUTING: nobody is notified | user input | AL_ASK, AL_KNOW | No owner named | User names an action group later | new |

## Intent acceptance

| Concrete intent and affected models/entities | State | Attributable user acceptance/reference | Status |
|---------------------------------------------|-------|----------------------------------------|--------|
| Reuse M_RAG and the five existing entities; two-flow tree as in the entity plan | accepted | S02 | done |
| Starting thresholds and unrouted alerts | accepted | S01 | done |
