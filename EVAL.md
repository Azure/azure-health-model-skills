# Evals

> **Work in progress.** The evals, their checks and the scripts are still changing and only partly tested.

Realistic prompts against a real project, graded with pass/fail checks. Prompts and checks are in [evals/evals.json](evals/evals.json); [evals/run.sh](evals/run.sh) runs them with GitHub Copilot CLI (default) or Claude Code.

| # | Skill | Prompt in short | Project copy |
|---|-------|-----------------|--------------|
| 1 | plan | Design a health model for this project | code |
| 2 | plan | Plan around slow answers, rate limits and a 99.9% promise | code |
| 3 | plan | Plan a health model, with nothing to plan from | empty |
| 4 | build | Build the plan from eval 1, verify, deploy; then "Yes, deploy it." | deployed |
| 5 | analyze | Why is this entity Unknown? (fill in a model ID first) | code |
| 6 | build | Build the plan onto a model clicked together in the portal; then "Yes, deploy it." | deployed |
| 7 | build | The last deployment failed halfway, make the model match the plan; then "Yes, deploy it." | deployed |
| 8 | build | The model was edited by hand, make it match the plan again; then "Yes, deploy it." | deployed |

`code` copies the committed files (`git archive HEAD`), `deployed` adds the local deployment state in `.azure`, `empty` is an empty folder. Uncommitted files and edits in the clone stay out.

Evals 6-8 start from an existing model that differs from the plan. Before the agent starts, [evals/seed.sh](evals/seed.sh) deletes and recreates the model `hm-eval-<seed>` (and its role assignments) in the demo's resource group from [evals/fixtures/existing-model](evals/fixtures/existing-model), and puts the fixture's plan in `docs/healthmodel`. It also deletes finished health model deployments from the resource group's history, the seed's own included, because agents read that history. The live model is saved as `model-before.json` after seeding, `model-turn1.json` after the first turn and `model-after.json` after the last. Health models aren't available in every region; set `HM_EVAL_MODEL_LOCATION` if `centralus` doesn't work for you.

## Setup

1. Install `copilot` (or `claude`), `jq`, `rsync`, `git` and `python3`, and sign in to Copilot.
2. Clone the test project:

   ```bash
   git clone https://github.com/Azure-Samples/azure-search-openai-demo ~/src/azure-search-openai-demo
   ```

3. For evals 4-8, sign in to a sandbox subscription and deploy the project from the clone (`azd up`, about 20 minutes). Then open the app and ask a few questions, so the signals have data.

   ```bash
   az login
   ```

4. Tell the runner where the project is:

   ```bash
   export HM_EVAL_PROJECT=~/src/azure-search-openai-demo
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

Copilot runs and grading use a fresh `COPILOT_HOME` per run, so your plugins, hooks and global instructions don't take part. `HM_EVAL_MODEL` and `HM_EVAL_EFFORT` pick the model and reasoning effort, `HM_EVAL_VARIANT` applies a skill variant from [evals/variants](evals/variants) to the iteration's skills snapshot.

## Compare skill versions

The runner copies `skills/` to `.eval/<iteration>/skills` only when that folder doesn't exist yet. To run another version, put it there first: the skills of a git ref, or an empty folder for no skill.

```bash
mkdir -p .eval/main-0 && git archive origin/main skills | tar -x -C .eval/main-0
```

```bash
mkdir -p .eval/no-skill-0/skills
```

Run and grade the same evals with the same model and effort in each iteration, one iteration after another: evals 6-8 reuse the same seeded models.

```bash
HM_EVAL_EFFORT=medium evals/run.sh main-0 6 7 8 && evals/grade.sh main-0 6 7 8
```

## Matrix

[evals/matrix.sh](evals/matrix.sh) runs evals 6-8 for every skill variant, model and reasoning effort, one cell after another, grades them and writes `.eval/<name>/matrix.md`. Running it again skips finished cells.

```bash
HM_MATRIX_MODELS="gpt-6.1-sol claude-sonnet-5.5" HM_MATRIX_EFFORTS="medium high" evals/matrix.sh matrix-1
```

The variants change when the build skill asks for approval: `full` (as it is: one approval before any write), `upfront` (one early yes for the whole change), `deletions-only` (the request approves everything but entity deletions, asked once before the first write) and `just-in-time` (entity deletions asked right before they run).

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
