#!/usr/bin/env bash
# Grade finished eval runs with Copilot CLI; writes grading.json next to each run.
# usage: evals/grade.sh <iteration> [eval-id...]   (default: every finished run in the iteration, in parallel)
#   HM_EVAL_WORKSPACE  results folder, default: healthmodel-skills-workspace next to the repo
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
ws=${HM_EVAL_WORKSPACE:-$(dirname "$repo")/healthmodel-skills-workspace}
iter=${1:?usage: evals/grade.sh <iteration> [eval-id...]}
shift

if [ $# -gt 0 ]; then
  dirs=()
  for id in "$@"; do dirs+=("$ws/$iter/eval-$id-$(jq -r --argjson id "$id" '.evals[] | select(.id == $id) | .name' "$here/evals.json")"); done
else
  dirs=("$ws/$iter"/eval-*)
fi

grade_one() {
  local dir=$1 run=$1/with_skill/run-1
  [ -f "$run/timing.json" ] || { echo "skip $(basename "$dir"): not finished"; return; }
  local args=(-p "Grade the eval run in $run. Follow $here/grader.md. The eval and its assertions are in $dir/eval_metadata.json, the skills under test in $ws/$iter/skills. Write $run/grading.json."
    -C "$run" --add-dir "$dir" --add-dir "$here" --add-dir "$ws/$iter/skills"
    --allow-all-tools --no-auto-update --share "$run/grading-transcript.md")
  # Grading only reads; block anything that changes Azure.
  for b in "azd" "az deployment" "az role" "az group create" "az group delete" "az resource delete" \
    "az rest --method put" "az rest --method patch" "az rest --method delete" "az monitor health-models create" \
    "az monitor health-models update" "az monitor health-models delete" "terraform apply" "terraform destroy"; do
    args+=(--deny-tool "shell($b)")
  done
  copilot "${args[@]}" > "$run/grading-summary.md" 2> "$run/grading-stderr.txt"
  if jq -e '.summary.total' "$run/grading.json" > /dev/null 2>&1; then
    echo "$(basename "$dir"): $(jq -r '"\(.summary.passed)/\(.summary.total)"' "$run/grading.json")"
  else
    echo "$(basename "$dir"): no valid grading.json, see $run/grading-summary.md"
  fi
}

for d in "${dirs[@]}"; do grade_one "$d" & done
wait
