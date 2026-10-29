# Evals

> **Work in progress.** The evals, their checks and the scripts are still changing and only partly tested.

Realistic prompts against real projects, graded with pass/fail checks. Prompts and checks are in [evals/evals.json](evals/evals.json); [evals/run.sh](evals/run.sh) runs them with GitHub Copilot CLI (default) or Claude Code.

| # | Skill | Prompt in short | Project copy |
|---|-------|-----------------|--------------|
| 1 | plan | Design a health model for this project | code |
| 2 | plan | Plan around slow answers, rate limits and a 99.9% promise | code |
| 3 | plan | Plan a health model, with nothing to plan from | empty |
| 4 | build | Build the plan from eval 1, verify, deploy; then "Yes, deploy it." | deployed |
| 5 | analyze | Why is this entity Unknown? (fill in a model ID first) | code |
| 6 | plan | Plan 3-4 health models to compare, for the travel agents sample | code |
| 7 | plan | Plan 3-4 health models to find the best of its three backends, for the travel agents sample | code |

`code` copies the files git tracks, `deployed` also keeps local deployment state, `empty` is an empty folder.

## Setup

1. Install `copilot` (or `claude`), `jq`, `rsync`, `git` and `python3`, and sign in to Copilot.
2. Clone the test projects into one folder (evals 6 and 7 use the travel agents sample, the others the search demo):

   ```bash
   git clone https://github.com/Azure-Samples/azure-search-openai-demo ~/src/azure-search-openai-demo
   ```

   ```bash
   git clone https://github.com/Azure-Samples/azure-ai-travel-agents ~/src/azure-ai-travel-agents
   ```

3. For evals 4 and 5, sign in to a sandbox subscription and deploy the project from the clone (`azd up`, about 20 minutes). Then open the app and ask a few questions, so the signals have data.

   ```bash
   az login
   ```

4. Tell the runner where the projects are:

   ```bash
   export HM_EVAL_PROJECTS=~/src
   ```

## Run

One command runs a full round with Copilot CLI: evals 1-3 in parallel, then eval 4 on eval 1's plan, then grading with Copilot and the comparison page. Eval 4 deploys a health model and its role assignments into the demo's resource group. Eval 5 is skipped until its prompt has a real model ID.

```bash
HM_EVAL_PREVIOUS=iteration-4 evals/run.sh iteration-5
```

Use a new iteration name each round; the skills are snapshotted once per iteration. Results go to `.eval/<iteration>/` in the repo, which git ignores (override with `HM_EVAL_WORKSPACE`), and the comparison page to `review.html` in it. The page needs the [skill-creator](https://github.com/anthropics/skills) skill in `~/.claude/skills/skill-creator` (override with `HM_SKILL_CREATOR`).

Single evals, without grading:

```bash
evals/run.sh iteration-5 3
```

With Claude Code instead of Copilot: `HM_EVAL_AGENT=claude`. The runner blocks `azd` deployments, deletes and Terraform apply; evals without `azure_writes` also can't deploy or assign roles.

Progress shows live in the terminal, prefixed with the eval ID. Each run folder keeps:

- `transcript.md` (and `transcript-2.md` for the approval turn): the full session, with every prompt, tool call, command output and reply
- `outputs/`: the files the skill wrote and its printed output (`final_response.md`)
- `logs/`: Copilot's own debug logs
- `timing.json`: time, tokens, credits or cost
- after grading: `grading.json`, plus the grader's `grading-transcript.md` and `grading-summary.md`

## Grade again

Grading runs as part of a full round. To grade (again) on its own, for all finished runs or some eval IDs:

```bash
evals/grade.sh iteration-5
```

It follows [evals/grader.md](evals/grader.md), may read Azure but can't change it, and writes `grading.json` next to each run.
