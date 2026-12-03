#!/usr/bin/env bash
# Seed the existing health model an eval starts from, or read it back after the run.
# usage: evals/seed.sh <state> <run-dir> before   reset model hm-eval-<state> in the project's azd resource group, deploy that
#                                                 state of fixtures/existing-model, render its plan into <run-dir>/project/docs/healthmodel,
#                                                 write <run-dir>/model-before.json
#        evals/seed.sh <state> <run-dir> <name>   only read the model back into <run-dir>/model-<name>.json
#   HM_EVAL_MODEL_LOCATION  region for the seeded model, default: centralus
set -uo pipefail
here=$(cd "$(dirname "$0")" && pwd)
fixture=$here/fixtures/existing-model
usage="usage: evals/seed.sh <state> <run-dir> before|<snapshot-name>"
state=${1:?$usage}
run=${2:?$usage}
snapshot=${3:?$usage}
project=$run/project
api=2026-11-01
arm=https://management.azure.com

envfile=$project/.azure/$(jq -r .defaultEnvironment "$project/.azure/config.json")/.env
[ -f "$envfile" ] || { echo "no azd environment in $project/.azure, the eval needs a deployed project" >&2; exit 1; }
env_value() { sed -n "s/^$1=\"\{0,1\}\([^\"]*\)\"\{0,1\}\$/\1/p" "$envfile"; }

sub=$(env_value AZURE_SUBSCRIPTION_ID)
rg=$(env_value AZURE_RESOURCE_GROUP)
model=hm-eval-$state
models=/subscriptions/$sub/resourceGroups/$rg/providers/Microsoft.CloudHealth/healthmodels
model_id=$models/$model

# All pages of a collection as one JSON array.
list() {
  local url=$1 all='[]' page
  while [ -n "$url" ]; do
    page=$(az rest --method get --url "$url" -o json) || return 1
    all=$(jq -c --argjson all "$all" '$all + .value' <<< "$page")
    url=$(jq -r '.nextLink // empty' <<< "$page")
  done
  echo "$all"
}

roles_of() { list "$arm/subscriptions/$sub/providers/Microsoft.Authorization/roleAssignments?api-version=2022-04-01&\$filter=principalId%20eq%20'$1'"; }

readback() {
  local m='null' ents='[]' rels='[]' defs='[]' roles='[]' principal
  if m=$(az rest --method get --url "$arm$model_id?api-version=$api" -o json 2> /dev/null); then
    ents=$(list "$arm$model_id/entities?api-version=$api") || return 1
    rels=$(list "$arm$model_id/relationships?api-version=$api") || return 1
    defs=$(list "$arm$model_id/signaldefinitions?api-version=$api") || return 1
    principal=$(jq -r '.identity.principalId // empty' <<< "$m")
    [ -z "$principal" ] || roles=$(roles_of "$principal") || return 1
  else
    m=null
  fi
  jq -n --arg root "$model" --argjson model "$m" --argjson ents "$ents" --argjson rels "$rels" --argjson defs "$defs" \
    --argjson roles "$roles" --argjson all "$(list "$arm$models?api-version=$api")" --slurpfile plan "$fixture/plan.json" '
    def pair: "\(.parent) -> \(.child)";
    ([$rels[] | {parent: .properties.parentEntityName, child: .properties.childEntityName} | pair] | sort) as $pairs |
    ([$plan[0].edges[] | .parent |= (if . == "ROOT" then $root else . end) | pair] | sort) as $planPairs |
    {
      model: $model, modelsInResourceGroup: [$all[].name],
      entities: $ents, relationships: $rels, signalDefinitions: $defs, roleAssignments: $roles,
      pairs: $pairs, planPairs: $planPairs,
      topology: {
        missing: ($planPairs - $pairs),
        extra: ($pairs - $planPairs),
        duplicates: ($pairs | group_by(.) | map(select(length > 1) | .[0])),
        notOneParent: ([$ents[].name | select(. != $root)] as $names
          | [$names[] as $n | {entity: $n, parents: [$rels[] | select(.properties.childEntityName == $n) | .properties.parentEntityName]}
          | select(.parents | length != 1)])
      }
    }'
}

if [ "$snapshot" != before ]; then
  readback > "$run/model-$snapshot.json"
  exit
fi

# Deployment history shows earlier health model attempts and the seed template itself; agents read it.
deployments=$arm/subscriptions/$sub/resourceGroups/$rg/providers/Microsoft.Resources/deployments
clear_history() {
  list "$deployments?api-version=2021-04-01" |
    jq -r '.[] | select(.properties.provisioningState | IN("Succeeded", "Failed", "Canceled"))
      | select(any(.properties.providers[]?; .namespace == "Microsoft.CloudHealth")) | .name' |
    while read -r name; do az rest --method delete --url "$deployments/$name?api-version=2021-04-01" > /dev/null 2>&1; done
}

# Render the plan with this deployment's names.
host() { local h=${1#*://}; echo "${h%%.*}"; }
app=$(host "$(env_value BACKEND_URI)")
openai=$(env_value AZURE_OPENAI_SERVICE)
search=$(env_value AZURE_SEARCH_SERVICE)
storage=$(env_value AZURE_STORAGE_ACCOUNT)
di=$(env_value AZURE_DOCUMENTINTELLIGENCE_SERVICE)
location=${HM_EVAL_MODEL_LOCATION:-centralus}
mkdir -p "$project/docs/healthmodel"
for f in modelspec.md plan.md; do
  SUBSCRIPTION=$sub RESOURCE_GROUP=$rg MODEL=$model LOCATION=$location APP=$app OPENAI=$openai SEARCH=$search STORAGE=$storage DI=$di \
    python3 -I -c 'import os, string, sys; sys.stdout.write(string.Template(open(sys.argv[1]).read()).substitute(os.environ))' \
    "$fixture/$f" > "$project/docs/healthmodel/$f" || exit 1
done

# Reset: remove an earlier copy and its role assignments, which would block the agent from assigning the same roles again.
if old=$(az rest --method get --url "$arm$model_id?api-version=$api" -o json 2> /dev/null); then
  principal=$(jq -r '.identity.principalId // empty' <<< "$old")
  if [ -n "$principal" ]; then
    for id in $(roles_of "$principal" | jq -r '.[].id'); do
      az rest --method delete --url "$arm$id?api-version=2022-04-01" > /dev/null || exit 1
    done
  fi
  az rest --method delete --url "$arm$model_id?api-version=$api" > /dev/null || exit 1
  for _ in $(seq 60); do
    az rest --method get --url "$arm$model_id?api-version=$api" > /dev/null 2>&1 || break
    sleep 5
  done
fi

rgs() { local v; v=$(env_value "$1"); echo "/subscriptions/$sub/resourceGroups/${v:-$rg}/providers"; }
resources=$(jq -nc --arg app "$(rgs _)/Microsoft.App/containerApps/$app" \
  --arg openai "$(rgs AZURE_OPENAI_RESOURCE_GROUP)/Microsoft.CognitiveServices/accounts/$openai" \
  --arg search "$(rgs AZURE_SEARCH_SERVICE_RESOURCE_GROUP)/Microsoft.Search/searchServices/$search" \
  --arg storage "$(rgs AZURE_STORAGE_RESOURCE_GROUP)/Microsoft.Storage/storageAccounts/$storage" \
  --arg di "$(rgs AZURE_DOCUMENTINTELLIGENCE_RESOURCE_GROUP)/Microsoft.CognitiveServices/accounts/$di" \
  --arg registry "$(rgs _)/Microsoft.ContainerRegistry/registries/$(host "$(env_value AZURE_CONTAINER_REGISTRY_ENDPOINT)")" \
  '{app: $app, openai: $openai, search: $search, storage: $storage, di: $di, registry: $registry}')
az deployment group create --subscription "$sub" --resource-group "$rg" --name "hm-eval-seed-$state" \
  --template-file "$fixture/seed.bicep" --parameters state="$state" healthModelName="$model" location="$location" resources="$resources" \
  --only-show-errors -o none || exit 1
clear_history

readback > "$run/model-before.json"
