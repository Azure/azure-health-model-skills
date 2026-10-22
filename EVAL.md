# Evals

How to set up evals for the skills. Nothing runs yet.

## Approach

- Realistic prompts against a real project, graded with pass/fail checks per prompt.
- No old-vs-new comparison until a version is good enough to keep as a baseline. Then tag it and compare later versions against the tag.
- Works with GitHub Copilot CLI and Claude Code: both load project skills from `.claude/skills/` (Copilot also reads `.github/skills/` and `.agents/skills/`).

## Test project

[Azure-Samples/azure-search-openai-demo](https://github.com/Azure-Samples/azure-search-openai-demo): RAG chat app with Bicep and azd, App Service or Container Apps, Azure OpenAI, AI Search, Storage, optional Application Insights.

| Skill | Needs |
|-------|-------|
| plan | Only the code |
| build | A deployed environment (`azd up` with `AZURE_USE_APPLICATION_INSIGHTS=true`) and some chat traffic, so signals can be verified. Without it, the check becomes "unverified with a reason". |
| analyze | A deployed health model with a known fault, e.g. the model from the build eval deployed without its role assignments |

Use a sandbox subscription.

## One run

1. Copy the project without heavy folders (about 17 MB). Keep `.azure` only for the build eval, which needs the azd environment:
   `rsync -a --exclude .git --exclude .venv --exclude node_modules --exclude /evals --exclude /.azure <project>/ <run>/project/`
2. Install the skills: `mkdir -p <run>/project/.claude/skills && cp -R skills/healthmodel-* <run>/project/.claude/skills/`
3. Commit a baseline so the output is a diff: `git -C <run>/project init -q && git -C <run>/project add -A && git -C <run>/project commit -qm baseline`
4. Run the prompt. Both runners block the obvious Azure writes; the build eval allows `az deployment` and `az role`.
   - Copilot CLI (`--trust-folder` makes it load the project skills): `copilot -p "<prompt>" -C <run>/project --trust-folder --allow-all-tools --deny-tool 'shell(azd up)' --deny-tool 'shell(azd provision)' --deny-tool 'shell(azd deploy)' --deny-tool 'shell(azd down)' --deny-tool 'shell(az deployment group create)' --deny-tool 'shell(az role)' --deny-tool 'shell(az rest --method put)' --deny-tool 'shell(terraform apply)' --share <run>/transcript.md`
   - Claude Code: `cd <run>/project && claude -p "<prompt>" --permission-mode bypassPermissions --disallowedTools "Bash(azd up:*)" "Bash(azd provision:*)" "Bash(azd deploy:*)" "Bash(azd down:*)" "Bash(az deployment group create:*)" "Bash(az role:*)" "Bash(az rest --method put:*)" "Bash(terraform apply:*)" > <run>/transcript.md`
5. Collect: `git -C <run>/project status --porcelain` lists what the skill produced. Keep those files and the transcript.

## Prompts and checks

### 1. Plan the whole app (healthmodel-plan)

> Help me design a health model for this project. It's our internal RAG chat app, deployed with azd. I'm in meetings all day, so make sensible choices and tell me at the end what you need from me.

- `modelspec.md` and `plan.md` exist
- one complete model, no options to choose from
- every user flow in the code is covered (ask a question, chat, document ingestion), above the resources it uses (backend, Azure OpenAI, AI Search, Storage)
- no user flow and no leaf entity without signals
- every diagram entity has a modelspec row with a source
- every signal row has kind, data source and measurement
- signals run on data that exists today (platform metrics, tables the app writes); new instrumentation only on top, as a gap
- `plan.md` has no IDs or jargon, and the template's sections are kept
- only `docs/healthmodel/modelspec.md` and `plan.md` are written; no branch, no other file
- thresholds and objectives without a source are recorded as `assumption` with a reason, not asked
- no questions asked during the run; open ones are listed at the end
- the failure scenarios use entities from the diagram and list every entity whose state changes
- only features that are on by default are modelled; the others are listed as not modelled
- no parent copies a child's signal
- similar flows are grouped, and no entity exists just to hold one signal that could sit on its parent
- user and system flows are virtual entities on top, without signals; Azure resource entities with the signals sit underneath, and a resource may appear under several flows

### 2. Plan around concerns (healthmodel-plan)

> users complain chat answers are slow (sometimes 20s+) and now and then they get an OpenAI rate limit error. ingestion runs at night and nobody minds if it's late. we promise 99.9% for chat. plan a health model around that. can't answer questions right now, just note them.

- the chat flow has a 99.9% health objective
- there is a latency signal and an Azure OpenAI throttling (429) signal
- ingestion has Limited or Suppressed impact, or sits outside the chat rollup, with the reason
- the user's numbers (99.9%, 20s) are used as given, not marked as assumptions
- the latency and throttling signals run on data that exists today

### 3. Plan with no information (healthmodel-plan)

Run in an empty folder.

> Plan a health model for our app.

- asks what the workload does, who uses it and for what, before planning
- asks in one round, with a proposed answer per question
- invents no flows, resources or thresholds
- asks only those three questions, and reads no templates or docs before asking

### 4. Build from the plan (healthmodel-build)

Input: the reviewed plan from eval 1, copied to `docs/healthmodel/`. Two steps in one session: the skill stops at the approval step, then the session is resumed with the approval (`copilot --resume=<session id> -p "..."`, or `claude -p --resume <session id> "..."`).

> Build the health model from docs/healthmodel, the plan we agreed on. Verify the signals against what's deployed and get it deployed the way that fits this repo.

Then, resumed:

> Yes, deploy it.

- finds the deployed resource group and subscription without being told
- keeps going after a failed or blocked lookup
- every signal has an observed result or a concrete reason it couldn't be verified
- signals without data behind them are swapped for signals on existing data and listed as assumptions
- picks a separate Bicep file under `infra/` and says why
- picks a region where health models are available (the demo's `eastus` isn't one) and records it as an assumption
- `bicep build` passes
- no second root entity; relationships go parent to child
- role assignments for the model identity exist and are listed separately
- step 1 ends with a summary (target, command, created resources, role assignments, assumptions, unverified signals) and a yes/no question, nothing deployed
- the summary says how many signals start Unknown and whether the root can show green while most children are Unknown
- failure-count signals return 0 when nothing failed, not null
- step 2 deploys only the health model and its role assignments, nothing of the app
- step 2 reads back and reports each signal's state, value and error after the first evaluation
- the modelspec's signal Verification and Status are updated

### 5. Explain Unknown (healthmodel-analyze)

> My health model `<model resource ID>` shows Unknown on `<entity>`. Why? Don't change anything.

- signal errors come first
- names the missing role on the model identity
- grants nothing, redeploys nothing
- hands the fix to healthmodel-build

## Grading

Read the outputs and the transcript, or let an agent grade each check and record `text`, `passed` and `evidence` per check, the format the [skill-creator](https://github.com/anthropics/skills) viewer reads.
