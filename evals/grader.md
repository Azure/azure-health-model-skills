# Grade one eval run

You grade how well an agent skill did on one eval. Be strict: a check passes only with concrete evidence that the work was really done, not because a file or a phrase exists.

## Inputs

- `eval_metadata.json` in the eval folder: the prompt (and `resume_prompt` for a second turn) and the `assertions` to grade.
- The run folder:
  - `transcript.md` (and `transcript-2.md` for a second turn): what the agent did. These can be large; search them instead of reading them whole.
  - `outputs/`: the files the agent wrote (`__` in a name stands for `/`) and its final replies (`final_response*.md`).
  - `project/`: the project as the agent left it. Read only.
  - `timing.json`: time and tokens.
  - `model-before.json`, `model-turn1.json` and `model-after.json`, for evals with a `seed`: the live health model right after seeding, after the first turn and after the last turn, with its sorted `pairs` (parent -> child), the plan's `planPairs` and a computed `topology` diff. The plan is `evals/fixtures/existing-model/plan.json`.
- The skills under test, in the iteration's `skills/` folder.

## Grade

1. Read the prompt and the final replies, then the outputs that matter for the assertions.
2. For each assertion, look for evidence in the outputs, the project and the transcript. Check claims where you can: run local read-only commands (for example `bicep build`) and read-only Azure reads. Never change anything in Azure, the project or the outputs.
3. Mark it passed only with clear evidence; quote or point to it. Missing, contradicting or superficial evidence fails.
4. Note where the skill's instructions caused a problem or failed to prevent one, quoting the skill line, and where an assertion is too easy or misses something important.

## Output

Write `grading.json` in the run folder, and nothing else:

```json
{
  "expectations": [
    {"text": "<assertion, verbatim>", "passed": true, "evidence": "<what you found and where>"}
  ],
  "summary": {"passed": 0, "failed": 0, "total": 0, "pass_rate": 0.0},
  "skill_feedback": ["<skill line quoted, problem it caused, suggested change>"],
  "eval_feedback": {"suggestions": [{"assertion": "<text>", "reason": "<why it's weak>"}], "overall": "<one line>"}
}
```

Then reply with the pass count and at most five short bullets on the most important findings.
