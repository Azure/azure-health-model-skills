# Health Model for the internal RAG chat

## What does health mean for my workload?

- Employees can ask questions and get answers from the company documents, with links to the sources.
- New documents reach the search, so answers stay current.

## User flows

| User flow | What users do | Depends on | Signals | Health target | Alert |
|-----------|---------------|------------|---------|---------------|-------|
| Ask questions | Ask a question, get an answer, open the source | Serve chat, Write answers, Find passages, Serve source files | Backend restarts, failed AI calls, search index full, storage full | None set | When unhealthy, urgent |
| Update knowledge | Upload documents so the chat can use them | Extract text, Create embeddings, Publish to index, Store documents | Failed text extraction, failed AI calls, search index full, storage full | None set | When unhealthy, low priority |

## Diagram

```mermaid
flowchart TB
    ROOT["Internal RAG chat"]:::model
    ASK["Ask questions<br/>Alert when unhealthy"]:::journey
    KNOW["Update knowledge<br/>Alert when unhealthy"]:::journey
    API["Serve chat"]:::system
    ANSWER["Write answers"]:::system
    FIND["Find passages"]:::system
    FILES["Serve source files"]:::system
    EXTRACT["Extract text"]:::system
    EMBED["Create embeddings"]:::system
    INDEX["Publish to index"]:::system
    STORE["Store documents"]:::system
    APP["Container Apps: ${APP} (chat)"]:::resource
    OAI1["Azure OpenAI: ${OPENAI} (chat)"]:::resource
    SRCH1["AI Search: ${SEARCH} (retrieval)"]:::resource
    ST1["Storage: ${STORAGE} (citations)"]:::resource
    DI["Document Intelligence: ${DI}"]:::resource
    OAI2["Azure OpenAI: ${OPENAI} (embeddings)"]:::resource
    SRCH2["AI Search: ${SEARCH} (indexing)"]:::resource
    ST2["Storage: ${STORAGE} (source documents)"]:::resource
    ROOT --> ASK & KNOW
    ASK --> API & ANSWER & FIND & FILES
    KNOW --> EXTRACT & EMBED & INDEX & STORE
    API --> APP
    ANSWER --> OAI1
    FIND --> SRCH1
    FILES --> ST1
    EXTRACT --> DI
    EMBED --> OAI2
    INDEX --> SRCH2
    STORE --> ST2

    classDef model fill:#164e63,stroke:#0891b2,color:#ffffff,stroke-width:2px
    classDef journey fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef system fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef resource fill:#f1f5f9,stroke:#64748b,color:#0f172a
```

**Colors:** green = user flows; blue = system components; gray = Azure resources.

Read top to bottom: what users do, the parts that make it work, then the Azure resources. Each flow has its own copy of the parts it uses. Each part takes the worst health of what it depends on.

## What happens when something breaks

| If this happens | The model shows | Alert |
|-----------------|-----------------|-------|
| The backend restarts more than twice in 5 minutes | Container Apps: ${APP} (chat), Serve chat, Ask questions and Internal RAG chat turn **Unhealthy** | Urgent alert |
| More than 20 AI calls fail in 5 minutes | Both Azure OpenAI boxes, Write answers, Create embeddings, Ask questions, Update knowledge and Internal RAG chat turn **Unhealthy** | Both alerts |
| Text extraction fails | Document Intelligence: ${DI}, Extract text, Update knowledge and Internal RAG chat turn **Unhealthy**; Ask questions stays **Healthy** | Low-priority alert |

## Assumptions

- Thresholds are common starting values, to tune after a week of real data.
- Nobody is notified yet.

## What to do next?

- Build it: "Build the health model from docs/healthmodel."
- Who should be notified when the chat breaks?
