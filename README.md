# Azure Monitor Health Model Skills

Use your AI agent to build Azure Monitor health models, discuss, understand, and refine them.

> **Work in progress.** These skills and their evaluation workflow are under active development.

## Other Azure skills and repositories

| Resource | What it provides |
|---|---|
| [microsoft/azure-skills](https://github.com/microsoft/azure-skills) | General Azure operations skills for GitHub Copilot and Claude. |
| [microsoft/skills](https://github.com/microsoft/skills) | Azure SDK skills, custom agents and Microsoft Foundry guidance. |

## Quick start

Install with the [Skills CLI](https://skills.sh/) and choose your skills and coding agents:

```bash
npx skills add Azure/healthmodel-skills
```

Installation is project-scoped by default. Add `--global` to make the skills available across projects.

## Features

| Skill | Use it to |
|---|---|
| [healthmodel-plan](skills/healthmodel-plan/SKILL.md) | Understand health modeling; create a brief of concerns, user/system flows and shared sources, with a source-backed entity plan. |
| [healthmodel-build](skills/healthmodel-build/SKILL.md) | Answer standalone metric, KQL and PromQL questions; author configuration and signal proposals; apply exact-reviewed operations only with separate explicit approval. |
| [healthmodel-analyze](skills/healthmodel-analyze/SKILL.md) | Observe scoped resources, relationships, model state and history, or diagnose health changes. Azure access stays read-only by effect. |

## Example prompts

Describe your Azure Monitor health model task to your agent:

> Help me design a health model for this project. Start with user flows, dependencies and health goals before proposing configuration.

> Our application was down yesterday, but the health model stayed healthy. Investigate missing signals or dependencies without changing Azure.

> Use healthmodel-build to write and verify a KQL query for checkout failures.

> Review this proposed model change and explain its rollup impact. Do not apply it.

## Native Waza evaluation

The evaluation surface defines one HelloAgents/AlwaysOn Azure case under `tests/evals/waza/`. **Live execution is unavailable.** The native pre-execution resource-scope guard is not integrated in the runner. External configuration or an isolation/approval JSON file cannot enable it.

```bash
npm run eval:validate
```

Local preparation binds a unique full `Microsoft.CloudHealth/healthmodels` ARM ID, seven exact lifecycle operations, pending separate delete approval, and a native task/grader to a private run directory. It does not contact Azure or an agent:

```bash
node tests/evals/run.mjs prepare --app-root <path-to-always-on-checkout> --subscription-id <id> --app-resource-group <name> --test-resource-group <name> --location <azure-region> --identity-client-id <client-id> --identity-tenant-id <tenant-id> --api-version <reviewed-supported-version>
```

Review the entire fresh `review.json`, then record separate local decisions using its `operationHash`. This compact file contains the complete scope, operations, bodies and visible approval, without the controller's duplicated prompt. `contract.json` remains internal controller state.

```bash
node tests/evals/run.mjs approve-local --run-dir <prepared-directory> --artifact-sha256 <reviewed-operation-hash> --lifecycle approved --delete approved
```

This timestamps the local review, regenerates `review.json` and binds the same approval into the controller contract and task prompt. It refuses if execution artifacts already exist. Grading requires the full viewed review artifact to match and approval to predate native evaluation/task/session start. This is local record consistency, **not independent authorization or permission to run Azure**; preparation never auto-approves.

- `npm run eval` always refuses before spawning any process. The raw authoring task is disabled. Do not execute prepared tasks directly.
- Waza `0.38.10` is required for native schema/grading, via `WAZA_BIN`, `--waza-bin`, or `PATH`. `npm run eval:validate -- --run-dir <prepared-directory>` checks bound material. Schema checks are not agent or Azure coverage.
- Future live admission requires **code integration** for the pre-execution guard, guarded launch, durable artifact capture, and ownership-safe timeout/interrupt reconciliation. Separately, externally configure and independently verify a dedicated test RG, least-privileged noninteractive identity, and tenant/subscription/scope restrictions. Review and approve the exact generated operations, including delete, before execution. This repository cannot attest to those prerequisites.
- The planned root lifecycle creates a model without identity/grants and modifies a reviewed tag. The app checkout and existing resources remain read-only. A separate proposal covers health-model brief, signal/query choices and configuration. Root provisioning/tag readback does not prove entity or application health.
- The proposed 1800-second timeout (120..7200 configurable) bounds sequential ARM long-running operations and read-only polling. It is not an observed completion guarantee. Automatic failure/interrupt cleanup is **not implemented**; no Azure cleanup is attempted by local commands, and absence remains unverified.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, validation scope, and pull request guidance.

## Security

For private vulnerability reporting guidance, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
