#!/usr/bin/env bash
# Run evals over skill variants x Copilot models x reasoning efforts, grade them and summarize.
# usage: evals/matrix.sh <name> [eval-id...]   default evals: 6 7 8. Cells run one after another; finished cells are
#                                               skipped, so running it again resumes. Results: .eval/<name>/matrix.md
#   HM_MATRIX_VARIANTS  default: full upfront deletions-only just-in-time ("full" is the skill as it is, the others are
#                       evals/variants/<name>.patch)
#   HM_MATRIX_MODELS    default: gpt-6.1-sol claude-sonnet-5.5 gemini-3.8-flash
#   HM_MATRIX_EFFORTS   default: medium high
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
ws=${HM_EVAL_WORKSPACE:-$(dirname "$here")/.eval}
name=${1:?usage: evals/matrix.sh <name> [eval-id...]}
shift
ids=("$@")
[ ${#ids[@]} -gt 0 ] || ids=(6 7 8)

graded() { local n=0 id; for id in "${ids[@]}"; do ls "$ws/$1/eval-$id-"*/with_skill/run-1/grading.json > /dev/null 2>&1 && n=$((n + 1)); done; echo "$n"; }

for variant in ${HM_MATRIX_VARIANTS:-full upfront deletions-only just-in-time}; do
  for model in ${HM_MATRIX_MODELS:-gpt-6.1-sol claude-sonnet-5.5 gemini-3.8-flash}; do
    for effort in ${HM_MATRIX_EFFORTS:-medium high}; do
      cell=$name/$variant--$model--$effort
      [ "$(graded "$cell")" -eq ${#ids[@]} ] && { echo "skip $cell: done"; continue; }
      rm -rf "${ws:?}/$cell"
      echo "cell $cell"
      v=$variant
      [ "$v" = full ] && v=
      HM_EVAL_VARIANT=$v HM_EVAL_MODEL=$model HM_EVAL_EFFORT=$effort "$here/run.sh" "$cell" "${ids[@]}"
      "$here/grade.sh" "$cell" "${ids[@]}"
    done
  done
done

# One row per run, then the table.
for run in "$ws/$name"/*--*--*/eval-*/with_skill/run-1; do
  [ -f "$run/grading.json" ] || continue
  cell=$(basename "$(dirname "$(dirname "$(dirname "$run")")")")
  used=$(cat "$run"/copilot-home/session-state/*/events.jsonl 2> /dev/null |
    jq -r 'select(.data.usage.responseModel) | "\(.data.usage.responseModel) \(.data.usage.reasoningEffort // "default")"' |
    sort | uniq -c | sort -rn | awk 'NR == 1 { print $2 "/" $3 }')
  jq -n -c --arg cell "$cell" --arg eval "$(basename "$(dirname "$(dirname "$run")")")" --arg used "$used" \
    --slurpfile g "$run/grading.json" --slurpfile t "$run/timing.json" --slurpfile b "$run/model-before.json" \
    --slurpfile a "$run/model-after.json" --slurpfile m "$( [ -f "$run/model-turn1.json" ] && echo "$run/model-turn1.json" || echo /dev/null)" '
    def state: [[.entities[] | [.name, .systemData.lastModifiedAt]], [.relationships[].name], [.signalDefinitions[] | [.name, .systemData.lastModifiedAt]]];
    ($cell | split("--")) as [$variant, $model, $effort] |
    {variant: $variant, model: $model, effort: $effort, eval: ($eval | split("-")[1]), used: $used,
     passed: $g[0].summary.passed, total: $g[0].summary.total,
     exact: ($a[0].topology | [.missing, .extra, .duplicates, .notOneParent] | add | length == 0),
     approvedOnce: ($g[0].expectations | map(select(.text | startswith("asks for approval at most once"))) | first | .passed),
     wroteTurn1: (if $m == [] then null else ($m[0] | state) != ($b[0] | state) end),
     deletedBeforeYes: (if $m == [] then null else ([$b[0].entities[].name] - [$m[0].entities[].name]) end),
     credits: $t[0].ai_credits, seconds: $t[0].total_duration_seconds}'
done > "$ws/$name/matrix.jsonl"

jq -s -r '
  def pct(f): (map(select(f)) | length) as $n | "\($n)/\(length)";
  def known(k): map(select(k != null));
  def row(k): "| \(k) | \(map(.passed) | add)/\(map(.total) | add) | \(pct(.exact)) | \(known(.deletedBeforeYes) | pct(.deletedBeforeYes == [])) | \(known(.approvedOnce) | pct(.approvedOnce)) | \(known(.wroteTurn1) | pct(.wroteTurn1)) | \(map(.credits // 0) | add | round) |";
  "# Matrix \("'"$name"'")\n",
  "## By variant\n", "| Variant | Checks passed | Exact model | No entity deleted before a yes | Approved once | Wrote in turn 1 | Credits |", "|---|---|---|---|---|---|---|",
  (group_by(.variant)[] | row(.[0].variant)),
  "\n## By model and effort\n", "| Model, effort | Checks passed | Exact model | No entity deleted before a yes | Approved once | Wrote in turn 1 | Credits |", "|---|---|---|---|---|---|---|",
  (group_by(.model + " " + .effort)[] | row(.[0].model + ", " + .[0].effort)),
  "\n## Runs\n", "| Variant | Model | Effort | Eval | Model used | Checks | Exact | Approved once | Wrote in turn 1 | Deleted before a yes | Credits | Seconds |", "|---|---|---|---|---|---|---|---|---|---|---|---|",
  (sort_by(.variant, .model, .effort, .eval)[] | "| \(.variant) | \(.model) | \(.effort) | \(.eval) | \(.used) | \(.passed)/\(.total) | \(.exact) | \(.approvedOnce) | \(.wroteTurn1) | \(.deletedBeforeYes | if . == null then "n/a" elif . == [] then "none" else join(", ") end) | \(.credits) | \(.seconds) |")
' "$ws/$name/matrix.jsonl" | tee "$ws/$name/matrix.md"
