#!/usr/bin/env bash
# Run evals from evals.json against a fresh copy of the test project.
# usage: evals/run.sh <iteration> <eval-id>...   (several ids run in parallel)
#   HM_EVAL_PROJECT    test project path (not needed for "empty" evals)
#   HM_EVAL_WORKSPACE  results folder, default: healthmodel-skills-workspace next to the repo
#   HM_EVAL_AGENT      copilot (default) or claude
#   HM_EVAL_EXCLUDE    extra rsync excludes for "deployed" copies, space separated
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
ws=${HM_EVAL_WORKSPACE:-$(dirname "$repo")/healthmodel-skills-workspace}
agent=${HM_EVAL_AGENT:-copilot}
iter=${1:?usage: evals/run.sh <iteration> <eval-id>...}
shift
[ $# -gt 0 ] || { echo "usage: evals/run.sh <iteration> <eval-id>..." >&2; exit 2; }

# One skills snapshot per iteration, so every eval in it sees the same version.
skills=$ws/$iter/skills
[ -d "$skills" ] || { mkdir -p "$ws/$iter" && cp -R "$repo/skills" "$skills"; }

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
    code) git -C "${HM_EVAL_PROJECT:?set HM_EVAL_PROJECT}" ls-files -z | rsync -a --from0 --files-from=- "$HM_EVAL_PROJECT/" "$run/project/" ;;
    deployed)
      local ex=(--exclude .git --exclude .venv --exclude node_modules --exclude __pycache__ --exclude .pytest_cache)
      for e in ${HM_EVAL_EXCLUDE:-}; do ex+=(--exclude "$e"); done
      rsync -a "${ex[@]}" "${HM_EVAL_PROJECT:?set HM_EVAL_PROJECT}/" "$run/project/" ;;
  esac
  local from path
  from=$(eval_field "$id" .input.from)
  if [ -n "$from" ]; then
    path=$(eval_field "$id" .input.path)
    mkdir -p "$run/project/$path"
    cp -R "$(eval_dir "$from")/with_skill/run-1/project/$path/." "$run/project/$path/"
  fi
  mkdir -p "$run/project/.claude/skills" && cp -R "$skills/"healthmodel-* "$run/project/.claude/skills/"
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
    local args=(-p "$prompt" -C "$run/project" --allow-all-tools --no-auto-update --share "$run/transcript$sfx.md")
    for b in "${blocks[@]}"; do args+=(--deny-tool "shell($b)"); done
    if [ "$n" = 1 ]; then
      args+=(--trust-folder)
    else
      # Copilot doesn't allow --trust-folder together with --resume.
      args+=(--resume="$(grep -oE 'copilot --resume=[0-9a-f-]+' "$run/stderr.txt" | tail -1 | cut -d= -f2)")
    fi
    copilot "${args[@]}" > "$run/outputs/final_response$sfx.md" 2> "$run/stderr$sfx.txt"
  else
    local args=(-p "$prompt" --output-format json --permission-mode bypassPermissions --disallowedTools)
    for b in "${blocks[@]}"; do args+=("Bash($b:*)"); done
    [ "$n" = 1 ] || args+=(--resume "$(jq -r .session_id "$run/claude.json")")
    (cd "$run/project" && claude "${args[@]}") > "$run/claude$sfx.json" 2> "$run/stderr$sfx.txt"
    jq -r .result "$run/claude$sfx.json" > "$run/outputs/final_response$sfx.md"
  fi
}

run_one() {
  local id=$1 dir run start code
  dir=$(eval_dir "$id")
  run=$dir/with_skill/run-1
  [ -n "$(eval_field "$id" .name)" ] || { echo "no eval with id $id" >&2; return 2; }
  prepare "$id" "$run" || return 1
  jq --argjson id "$id" '.evals[] | select(.id == $id) | {eval_id: .id, eval_name: .name, prompt, resume_prompt, assertions: .expectations}' \
    "$here/evals.json" > "$dir/eval_metadata.json"
  start=$(date +%s)
  turn "$id" "$run" 1 "$(eval_field "$id" .prompt)"
  code=$?
  if [ $code -eq 0 ] && [ -n "$(eval_field "$id" .resume_prompt)" ]; then
    turn "$id" "$run" 2 "$(eval_field "$id" .resume_prompt)"
    code=$?
  fi
  jq -n --argjson s $(( $(date +%s) - start )) --argjson c $code '{total_duration_seconds: $s, exit_code: $c}' > "$run/timing.json"
  python3 "$here/usage.py" "$run"
  (cd "$run/project" && git add -A && git diff --cached --name-only --diff-filter=AM | while read -r f; do
    cp "$f" "$run/outputs/$(echo "$f" | sed 's#/#__#g')"
  done)
  echo "eval $id done, exit $code: $run"
}

for id in "$@"; do run_one "$id" & done
wait
