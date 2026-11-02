# Azure Monitor Health Model Skills

Use your AI agent to build Azure Monitor health models, discuss, understand, and refine them.

> **Work in progress.** These skills are under active development.

## Other Azure skills and repositories

| Resource | What it provides |
|---|---|
| [microsoft/azure-skills](https://github.com/microsoft/azure-skills) | General Azure operations skills for GitHub Copilot and Claude. |
| [microsoft/skills](https://github.com/microsoft/skills) | Azure SDK skills, custom agents and Microsoft Foundry guidance. |

## Quick start

Install with the [Skills CLI](https://skills.sh/) and choose your skills and coding agents:

```bash
npx skills add Azure/azure-health-model-skills
```

Installation is project-scoped by default. Add `--global` to make the skills available across projects.

## Features

| Skill |
|---|
| [healthmodel-plan](skills/healthmodel-plan/SKILL.md) | 
| [healthmodel-build](skills/healthmodel-build/SKILL.md) | 
| [healthmodel-analyze](skills/healthmodel-analyze/SKILL.md) |

## Example prompts

Describe your Azure Monitor health model task to your agent:

> Help me design a health model for this project

> Our application was down yesterday, but the health model stayed healthy. Investigate missing signals or dependencies without changing Azure.

> Use healthmodel-build to write and verify a KQL query for checkout failures.

> Review this proposed model change and explain its rollup impact. Do not apply it.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and pull request guidance.

## Security

For private vulnerability reporting guidance, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
