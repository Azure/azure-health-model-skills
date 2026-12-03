#!/usr/bin/env bash
# Run evals from evals.json against a fresh copy of the test project.
# usage: evals/run.sh <iteration>               full round: all evals in order, then grading and the comparison page
#        evals/run.sh <iteration> <eval-id>...  only these evals, in parallel
#   HM_EVAL_PROJECT    test project path (not needed for "empty" evals)
#   HM_EVAL_WORKSPACE  results folder, default: .eval in the repo (gitignored)
#   HM_EVAL_AGENT      copilot (default) or claude
#   HM_EVAL_MODEL      Copilot model, default: the account's default
#   HM_EVAL_EFFORT     Copilot reasoning effort (none, minimal, low, medium, high, xhigh, max), default: the model's default
#   HM_EVAL_VARIANT    skill variant: apply evals/variants/<name>.patch to the iteration's skills snapshot
#   HM_EVAL_PREVIOUS   earlier iteration to compare with on the comparison page
#   HM_EVAL_MODEL_LOCATION  region of the health model that evals with a "seed" start from, default: centralus
#   HM_SKILL_CREATOR   skill-creator folder for the comparison page, default: ~/.claude/skills/skill-creator
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
ws=${HM_EVAL_WORKSPACE:-$repo/.eval}
agent=${HM_EVAL_AGENT:-copilot}
iter=${1:?usage: evals/run.sh <iteration> [eval-id...]}
shift

for tool in "$agent" jq rsync git python3; do
  command -v "$tool" > /dev/null || { echo "missing $tool, see EVAL.md" >&2; exit 1; }
done

# One skills snapshot per iteration, so every eval in it sees the same version.
skills=$ws/$iter/skills
if [ ! -d "$skills" ]; then
  mkdir -p "$ws/$iter" && cp -R "$repo/skills" "$skills"
  [ -z "${HM_EVAL_VARIANT:-}" ] || patch -s -p1 -d "$ws/$iter" < "$here/variants/$HM_EVAL_VARIANT.patch" || { rm -rf "$skills"; exit 1; }
fi

eval_field() { jq -r --argjson id "$1" ".evals[] | select(.id == \$id) | $2 // empty" "$here/evals.json"; }
eval_dir() { echo "$ws/$iter/eval-$1-$(eval_field "$1" .name)"; }

# Command prefixes the agent may not run. Evals without azure_writes may not change Azure at all.
blocked() {
  printf '%s\n' "azd up" "azd provision" "azd deploy" "azd down" "az group delete" "az resource delete" "terraform apply" "terraform destroy"
  [ "$(eval_field "$1" .azure_writes)" = true ] || printf '%s\n' "az deployment" "az role" "az group create" \
    "az rest --method put" "az rest --method patch" "az rest --method delete" "az monitor health-models create"
}

prepare() {
  local id=$1 run=$2 project
  project=$(eval_field "$id" .project)
  rm -rf "$run" && mkdir -p "$run/outputs" "$run/project"
  case $project in
    # Committed files only, so leftovers and local edits in the clone don't leak into runs.
    code) git -C "${HM_EVAL_PROJECT:?set HM_EVAL_PROJECT}" archive HEAD | tar -x -C "$run/project" ;;
    deployed)
      git -C "${HM_EVAL_PROJECT:?set HM_EVAL_PROJECT}" archive HEAD | tar -x -C "$run/project"
      rsync -a "$HM_EVAL_PROJECT/.azure" "$run/project/" ;;
  esac
  local from path
  from=$(eval_field "$id" .input.from)
  if [ -n "$from" ]; then
    path=$(eval_field "$id" .input.path)
    mkdir -p "$run/project/$path"
    cp -R "$(eval_dir "$from")/with_skill/run-1/project/$path/." "$run/project/$path/"
  fi
  local seed
  seed=$(eval_field "$id" .seed)
  if [ -n "$seed" ]; then "$here/seed.sh" "$seed" "$run" before || return 1; fi
  mkdir -p "$run/project/.claude/skills" && cp -R "$skills/." "$run/project/.claude/skills/"
  git -C "$run/project" init -q && git -C "$run/project" add -A
  git -C "$run/project" -c user.email=eval@local -c user.name=eval commit -qm baseline --allow-empty
}

# turn <n> <prompt>: n=1 starts the session, n=2 resumes it.
turn() {
  local id=$1 run=$2 n=$3 prompt=$4 sfx=""
  [ "$n" = 1 ] || sfx="-$n"
  local blocks=()
  while IFS= read -r b; do blocks+=("$b"); done < <(blocked "$id")
  if [ "$agent" = copilot ]; then
    # Nobody can approve a prompt here: allow ARM URLs in commands and /tmp, which agents use for scratch files.
    local args=(-p "$prompt" -C "$run/project" --allow-all-tools --allow-url management.azure.com --add-dir /tmp --no-auto-update --share "$run/transcript$sfx.md" --log-dir "$run/logs")
    for b in "${blocks[@]}"; do args+=(--deny-tool "shell($b)"); done
    [ -z "${HM_EVAL_MODEL:-}" ] || args+=(--model "$HM_EVAL_MODEL")
    [ -z "${HM_EVAL_EFFORT:-}" ] || args+=(--reasoning-effort "$HM_EVAL_EFFORT")
    if [ "$n" = 1 ]; then
      args+=(--trust-folder)
    else
      # Copilot doesn't allow --trust-folder together with --resume.
      args+=(--resume="$(grep -oE 'copilot --resume=[0-9a-f-]+' "$run/stderr.txt" | tail -1 | cut -d= -f2)")
    fi
    # Show progress live, prefixed with the eval id, and keep it as the final response.
    # A fresh home per run: the user's plugins, hooks and global instructions stay out.
    COPILOT_HOME="$run/copilot-home" copilot "${args[@]}" 2> "$run/stderr$sfx.txt" | tee "$run/outputs/final_response$sfx.md" | awk -v p="[eval $id] " '{ print p $0; fflush() }'
  else
    local args=(-p "$prompt" --output-format json --permission-mode bypassPermissions --disallowedTools)
    for b in "${blocks[@]}"; do args+=("Bash($b:*)"); done
    [ "$n" = 1 ] || args+=(--resume "$(jq -r .session_id "$run/claude.json")")
    (cd "$run/project" && claude "${args[@]}") > "$run/claude$sfx.json" 2> "$run/stderr$sfx.txt"
    jq -r .result "$run/claude$sfx.json" > "$run/outputs/final_response$sfx.md"
  fi
}

setup() {
  local id=$1 dir
  dir=$(eval_dir "$id")
  [ -n "$(eval_field "$id" .name)" ] || { echo "no eval with id $id" >&2; return 2; }
  prepare "$id" "$dir/with_skill/run-1" || return 1
  jq --argjson id "$id" '.evals[] | select(.id == $id) | {eval_id: .id, eval_name: .name, prompt, resume_prompt, assertions: .expectations}' \
    "$here/evals.json" > "$dir/eval_metadata.json"
}

run_one() {
  local id=$1 run start code seed
  run=$(eval_dir "$id")/with_skill/run-1
  seed=$(eval_field "$id" .seed)
  start=$(date +%s)
  turn "$id" "$run" 1 "$(eval_field "$id" .prompt)"
  code=$?
  if [ $code -eq 0 ] && [ -n "$(eval_field "$id" .resume_prompt)" ]; then
    [ -z "$seed" ] || "$here/seed.sh" "$seed" "$run" turn1
    turn "$id" "$run" 2 "$(eval_field "$id" .resume_prompt)"
    code=$?
  fi
  [ -z "$seed" ] || "$here/seed.sh" "$seed" "$run" after
  jq -n --argjson s $(( $(date +%s) - start )) --argjson c $code '{total_duration_seconds: $s, exit_code: $c}' > "$run/timing.json"
  python3 "$here/usage.py" "$run"
  (cd "$run/project" && git add -A && git diff --cached --name-only --diff-filter=AM | while read -r f; do
    cp "$f" "$run/outputs/$(echo "$f" | sed 's#/#__#g')"
  done)
  echo "eval $id done, exit $code: $run"
}

# Each seed deletes finished deployment records, also one another seed is still confirming,
# so a batch sets up its evals one at a time and only then runs them in parallel.
batch() {
  local ready=() id
  for id in "$@"; do setup "$id" && ready+=("$id"); done
  for id in ${ready[@]+"${ready[@]}"}; do run_one "$id" & done
  wait
}

if [ $# -gt 0 ]; then
  batch "$@"
  exit
fi

# Full round. Evals that build on another eval's output run after it; evals whose prompt
# still has a <placeholder> are skipped until it's filled in.
[ -n "${HM_EVAL_PROJECT:-}" ] || { echo "set HM_EVAL_PROJECT, see EVAL.md" >&2; exit 1; }
for id in $(jq -r '.evals[] | select(.prompt | test("<[^>]+>")) | .id' "$here/evals.json"); do
  echo "skip eval $id: fill in the placeholders in its prompt in evals.json"
done
for phase in 'select(.input == null)' 'select(.input != null)'; do
  ids=()
  for id in $(jq -r ".evals[] | select(.prompt | test(\"<[^>]+>\") | not) | $phase | .id" "$here/evals.json"); do ids+=("$id"); done
  batch ${ids[@]+"${ids[@]}"}
done

"$here/grade.sh" "$iter"

sc=${HM_SKILL_CREATOR:-$HOME/.claude/skills/skill-creator}
if [ -d "$sc/eval-viewer" ]; then
  prev=()
  [ -n "${HM_EVAL_PREVIOUS:-}" ] && prev=(--previous-workspace "$ws/$HM_EVAL_PREVIOUS")
  (cd "$sc" && python3 -m scripts.aggregate_benchmark "$ws/$iter" --skill-name healthmodel-skills > /dev/null &&
    python3 eval-viewer/generate_review.py "$ws/$iter" --skill-name healthmodel-skills --benchmark "$ws/$iter/benchmark.json" \
      ${prev[@]+"${prev[@]}"} --static "$ws/$iter/review.html" > /dev/null) && echo "comparison page: $ws/$iter/review.html"
else
  echo "no skill-creator at $sc, skipped the comparison page"
fi
