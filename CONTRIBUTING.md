# Contributing

Thanks for helping improve Azure Monitor Health Model Skills.

## Clone

```bash
git clone https://github.com/Azure/healthmodel-skills.git
cd healthmodel-skills
```

For skill installation, use the [README quick start](README.md#quick-start).

## Where to make changes

- Primary editable skill surfaces are under `skills/`:
  - `skills/healthmodel-plan/SKILL.md`
  - `skills/healthmodel-build/SKILL.md`
  - `skills/healthmodel-analyze/SKILL.md`
- Plugin metadata is under `.claude-plugin/`:
  - `.claude-plugin/plugin.json`
  - `.claude-plugin/marketplace.json`

Plan owns the shared modelspec/source contract and entity derivation, with its scaffold at `skills/healthmodel-plan/templates/modelspec.md`. During model-linked work, all three skills return affected row status, dated input/decisions and evidence to the same designated modelspec; standalone answers need no modelspec. Build owns measurement/query guidance, proposal-only configuration/signal authoring and separately approved application. Analyze owns read-only Azure observation, including scoped existing-alert-rule lookup, and diagnosis. Keep each skill's conditional guidance inside its own directory.

## Pull requests

- Keep pull requests focused and scoped to one coherent change.
- Update related documentation when behavior, commands, or expectations change.
- Describe how you checked the affected skills and references.

## Security reporting

Do not report security vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md) for private reporting guidance.

## Code of conduct and CLA

- This project follows the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
- See the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com).
- If a pull request is flagged for a Contributor License Agreement, follow the instructions from the check. Microsoft CLA details are at [opensource.microsoft.com/cla](https://opensource.microsoft.com/cla/).

## License

By contributing to this repository, you agree that your contributions are licensed under the [MIT License](LICENSE).
