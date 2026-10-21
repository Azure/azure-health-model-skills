---
name: healthmodel-plan
description: "Plan to build an Azure Monitor health model. Following health model practices and concepts and delivering on a detailed modelspec and plan."
---

# Health model plan

## Health theory foundation
- read this to learn about health modelling https://learn.microsoft.com/en-us/azure/well-architected/design-guides/health-modeling
- read the concepts of Azure health models from here https://learn.microsoft.com/en-us/azure/azure-monitor/health-models/concepts

## Goal of this skill
Explain health modelling concepts and help the user build a health model plan or update an existing health model or plan.

## Agent guidelines
- ideally the majority of the work is done by the agent
- ideally the skills is invoked in a project or environment with files or other information available about a workload or application
- if its not possible to write files, the agent should find other ways to keep track and inform the users and provide a final plan
- as a result there should be a easy to read, visual plan.md that represents the health model the agent suggests to build.
- additionally the skill will create a modelspec.md with where it details out the full reasoning
- use research and subagents and use native plan and todo tools where available

## Desired input

To create a plan and modelspec, the skill requires at least one of the following inputs from the user:

- Architecture overview, high level system diagrams
- Operational concerns, such as reliability, performance, and availability requirements.
- User commitments and expectations for service levels.
- Any existing health model context or documentation.
- Observed issues, incidents, or gaps in telemetry that may affect health assessment.
- User and system flows, the health objective for each flow, their dependencies, and shared source material.
- Where the user wants alerts placed, relevant existing alert-rule references/inventory, and any notification-routing choices.

If you can't find any of the information or there's a lack of information, report it as gap in the modelspec with either `user input` or `research/lookup`.

## Terminology

Answer concept questions from the context the user already provided. Use plain, concrete language. Do not require an interview, modelspec, or another skill invocation for a concept-only answer.

This are the important health modelling terms that we want to introduce to the user:

- **Entities** represent user flows, system flows, Azure resources or any other component required to build the health model. Alerts are on the entities, but also you can configure the health rollup. Entities have their own health state and health history and external health reports are sent to entities. Deleting an entity also make you lose it's history. Each health model comes with a root entity that has the same name as the health model.
- **Signals** provide health evidence. They can be based on Log Analytics Queries, Azure Monitor metrics or Azure Monitor Workspace PromQL queries. If a signal is deleted, you'll lose it's health history. There are also signal aggregation groups, that allow multiple signals to have a custom rollup.
- **Relationships** propagate dependency into entity health. At the top level, the entities should have a relationship to the health model root entity.
- **Signal Definition** signals can be saved as resuable definitions, which is the recommended way to manage them. Their thershold can be overridden on the entity level.
- **Health objectives** how much percentage of time an entity is expected to be healthy.
- **Health States** define the condition of an entity based on its signals and relationships.
  - **Healthy** means working as expected.
  - **Degraded** means diminished function or performance.
  - **Unhealthy** means not working or unacceptable performance.
  - **Unknown** means insufficient evidence/signals.

### Subject of health
- Health means that the expected value is being produced
- Health can be of an azure resource, e.g. VM, but health modelling is ultimately about aggregating a lot of lower level health signals and roll them up into what is meaningful for the user or business
- Health models can be nested, to allow others to directly consume aggregated health.

### How to build a health model with this skill
- before you start, read [the modelspec template](templates/modelspec.md) and the [plan template](templates/plan.md)
- the COMMENTS are important for YOU as the AI.
- create a copy of the modelspec template and this will be the working document for the remainder of the planning
- in the end create a plan.md that summarizes the health model and the decisions made and is easy to understand
- if you talk to the user, keep your answers short, concise and informative
- don't repeat details that are in the modelspec as well
- if the modelspec becomes to large, it's fine to split it into multiple files
- use awk or other tools to managed the content in the modelspec if its more efficient
- adhere to the output shape and keep it as shared progress/source contract
- create or refine the modelspec and entity plan from conversation context or any user-provided file
- the user can also point to an existing modelspec or ask for a different way to keep track
- treat the modelspec as "code", so don't add prosa, but proofable, reliable information in a clear structure

### Capture context and sources
- at the top most of the modelspec are the user flows, which is what other people, stakeholders, see and expect from the health model subject
- give stable identities to the collected data and sources and reference them in decisions. It should be transparent where information comes from and on what decisions are based on

### Draw the high-level model
- in the end, the goal is something that is helpful and the user can relate to
- to make sure the user can agree on what is being built, it's helpful to visualize it and make sure it's understood
- in the modelspec there's a mermaid diagram as example, but if there's another established pattern the user prefers, that's fine too

### Derive entities and resolve gaps
- when come up with entities, record it's idendity and why it needs to exist in short terms and references
- the same is true for all parts of the health model, we need to have transparency on how the information that was given to come up with the health model is being used to build the health model
- this helps that if source information changes, it'll be easier to update also the health model
- don't invent anything, record gaps and lack of information, and help the user to follow up on it
- classify each gap as `research/lookup` for discoverable facts or `user input` for when a user input is required

### Place alerts and find existing rules
- based on the users concerns and input, which can also contain diagnostic data, exising valuable or not valuable alerts, place them into the model and think how they could be surfaced through the model

## Follow through
- use the ask_user tool or other ways to follow up with the user on the gaps
- use visualization, canvas or other tools to engage the user and encourage that they understand what is being built