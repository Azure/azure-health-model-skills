# Evals

Realistic prompts against a real project, graded with pass/fail checks. Prompts and checks are in [evals/evals.json](evals/evals.json); [evals/run.sh](evals/run.sh) runs them with GitHub Copilot CLI (default) or Claude Code.

| # | Skill | Prompt in short | Project copy |
|---|-------|-----------------|--------------|
| 1 | plan | Design a health model for this project | code |
| 2 | plan | Plan around slow answers, rate limits and a 99.9% promise | code |
| 3 | plan | Plan a health model, with nothing to plan from | empty |
| 4 | build | Build the plan from eval 1, verify, deploy; then "Yes, deploy it." | deployed |
| 5 | analyze | Why is this entity Unknown? (fill in a model ID first) | code |

`code` copies the files git tracks, `deployed` also keeps local deployment state, `empty` is an empty folder.

## Setup

1. Install `copilot` (or `claude`), `jq`, `rsync`, `git` and `python3`, and sign in to Copilot.
2. Clone the test project:

   ```bash
   git clone https://github.com/Azure-Samples/azure-search-openai-demo ~/src/azure-search-openai-demo
   ```

3. For evals 4 and 5, sign in to a sandbox subscription and deploy the project from the clone (`azd up`, about 20 minutes). Then open the app and ask a few questions, so the signals have data.

   ```bash
   az login
   ```

4. Tell the runner where the project is:

   ```bash
   export HM_EVAL_PROJECT=~/src/azure-search-openai-demo
   ```

## Run

Start each round with a new iteration name. The skills are snapshotted once per iteration, and results go to `../healthmodel-skills-workspace/<iteration>/` (override with `HM_EVAL_WORKSPACE`).

```bash
evals/run.sh iteration-4 1 2 3
```

Eval 4 uses eval 1's plan, so run it afterwards. It deploys a health model and its role assignments into the demo's resource group after the automatic "Yes, deploy it."

```bash
evals/run.sh iteration-4 4
```

With Claude Code instead of Copilot:

```bash
HM_EVAL_AGENT=claude evals/run.sh iteration-4 1 2 3
```

Each run folder has `outputs/` (the files the skill wrote and its final reply), `transcript.md` and `timing.json` (time, tokens, credits or cost). The runner blocks `azd` deployments, deletes and Terraform apply; evals without `azure_writes` also can't deploy or assign roles.

## Grade and compare

Grade each run with an agent that has the [skill-creator](https://github.com/anthropics/skills) skill, e.g. "Grade `<workspace>/iteration-4/eval-1-plan-whole-app/with_skill/run-1` against the assertions in its `eval_metadata.json`, following skill-creator's `agents/grader.md`." It writes `grading.json` next to the run.

Then build the comparison page, from the skill-creator folder:

```bash
python3 -m scripts.aggregate_benchmark <workspace>/iteration-4 --skill-name healthmodel-skills
```

```bash
python3 eval-viewer/generate_review.py <workspace>/iteration-4 --skill-name healthmodel-skills --benchmark <workspace>/iteration-4/benchmark.json --previous-workspace <workspace>/iteration-3 --static <workspace>/iteration-4/review.html
```
