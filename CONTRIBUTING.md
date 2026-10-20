# Contributing

Thanks for helping improve Azure Monitor Health Model Skills.

## Clone and prerequisites

```bash
git clone https://github.com/Azure/healthmodel-skills.git
cd healthmodel-skills
```

- Node.js `>=22.22.0` is required (`package.json` engines).
- Use the existing repository scripts:
  - `npm run eval:validate`
  - `npm run eval`
- Native Waza `0.38.10` is required for the evaluation workflow.

For skill installation, use the [README quick start](README.md#quick-start).

## Where to make changes

- Primary editable skill surfaces are under `skills/`:
  - `skills/healthmodel-plan/SKILL.md`
  - `skills/healthmodel-build/SKILL.md`
  - `skills/healthmodel-analyze/SKILL.md`
- Plugin metadata is under `.claude-plugin/`:
  - `.claude-plugin/plugin.json`
  - `.claude-plugin/marketplace.json`
- Evaluation assets are under `tests/evals/`:
  - `tests/evals/run.mjs`
  - `tests/evals/proof.mjs`
  - `tests/evals/waza/eval.yaml`
  - `tests/evals/waza/tasks/live-healthmodel-lifecycle.yaml`
  - `tests/evals/waza/rubrics/live-healthmodel-lifecycle.md`
  - `tests/evals/AGENTS.md`

Plan owns the brief/source contract and entity derivation, with its scaffold at `skills/healthmodel-plan/templates/brief.md`. Build owns measurement/query guidance, proposal-only configuration/signal authoring and separately approved application. Analyze owns read-only Azure observation and diagnosis. Keep each skill's conditional guidance inside its own directory.

## Validation

Structure/schema validation:

```bash
npm run eval:validate
```

Local run material can be prepared without inference or Azure access:

```bash
node tests/evals/run.mjs prepare --app-root <path-to-always-on-checkout> --subscription-id <id> --app-resource-group <name> --test-resource-group <name> --location <azure-region> --identity-client-id <client-id> --identity-tenant-id <tenant-id> --api-version <reviewed-supported-version>
```

Notes:

- `eval:validate` verifies native schema only. Add `-- --run-dir <prepared-directory>` to validate bound material. Neither command proves agent or Azure behavior.
- `npm run eval` unconditionally refuses. Missing **guard code integration**, guarded launch, live artifact persistence and failure/interrupt reconciliation must be implemented before live admission. External configuration or self-authored isolation/approval files cannot unlock it.
- External setup is a separate prerequisite: independently verified dedicated test RG, restricted noninteractive identity and permitted tenant/subscription/resource scope. Do not login, create credentials, provision infrastructure or change IAM as part of local validation.
- Preparation produces controller `contract.json`, compact `review.json`, pending `approval.json`, one native task/eval and blocked `state.json`. The review file contains complete canonical scope/operations/bodies, `operationHash` and approval, not the duplicated controller prompt. It is not approval. Exact operation review and separate delete approval are still required. Do not execute prepared material directly.
- After reviewing the complete fresh `review.json`, `node tests/evals/run.mjs approve-local --run-dir <directory> --artifact-sha256 <operationHash> --lifecycle approved --delete approved` records separate local decisions and `approvedAt`, regenerates the review file and updates the visible contract/task prompts together. Either decision can instead be `rejected`. Existing execution artifacts prevent this operation. Grading rejects pending, mismatched, post-hoc or late approvals and incomplete/stale review views, including line-numbered partial reads. The hash is canonical operation data, not a signature or independent Azure authority. Local approval never unlocks `run`.
- Grading is designed for native execution with `--skip-graders`, then post-persistence `waza grade`. Its native `program` grader calls the same structured checker as wrapper artifact verification and compares the grader's candidate-output stdin with the persisted run. It requires native result JSON, canonical tool events, a paired task transcript and a complete session log. The rubric judges proposal quality only. CLI exit zero alone is not a grade pass.
- Waza 0.38.10 implements `tool_calls`, but its `eval.validate` schema rejects that type. The task uses schema/runtime-supported `tool_constraint` for native tool-use constraints; the shared checker validates distinct ordered calls and actual Azure responses.
- Waza's inline `code` grader defaults to Python, and its JavaScript subprocess synchronously reads stdin. Native local probes with full-size evidence hit `EAGAIN` on macOS with Node 22 and 26. The `program` grader avoids that transport limitation by reading stdin asynchronously; no inline keyword assertions remain.
- The 1800-second proposed timeout allows sequential ARM long-running operations and read-only polling within a finite budget (120..7200 seconds). No completion time or automatic cleanup is currently guaranteed. Failed/partial artifacts cannot pass; cleanup and final absence remain unverified without live evidence.

## Pull requests

- Keep pull requests focused and scoped to one coherent change.
- Update related documentation when behavior, commands, or expectations change.
- Include a short validation summary with the commands you ran.

## Security reporting

Do not report security vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md) for private reporting guidance.

## Code of conduct and CLA

- This project follows the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
- See the [Code of Conduct FAQ](https://opensource.microsoft.com/codeofconduct/faq/) or contact [opencode@microsoft.com](mailto:opencode@microsoft.com).
- If a pull request is flagged for a Contributor License Agreement, follow the instructions from the check. Microsoft CLA details are at [opensource.microsoft.com/cla](https://opensource.microsoft.com/cla/).

## License

By contributing to this repository, you agree that your contributions are licensed under the [MIT License](LICENSE).
