// Seeds an existing health model for the existing-model evals: the build skill finds it and has to make it match plan.json.
//   chain:   a model clicked together in the portal; five of the plan's entities, linked in a chain that the plan rearranges
//   partial: the plan, half applied; the five chain links are still there and the five links replacing them are missing
//   drift:   the plan, then edited by hand: an extra entity, a wrong parent, a changed threshold, a renamed and a deleted entity

@allowed([
  'chain'
  'partial'
  'drift'
])
param state string

param healthModelName string

param location string

@description('Resource IDs by key: app, openai, search, storage, di, registry')
param resources object

var plan = loadJsonContent('plan.json')

// Entity and relationship names a portal user would get: GUIDs.
var serveChat = '42c61679-e351-49f5-8be5-14479f104ccb'
var openaiChat = 'b49a85c7-8adb-42fd-92f2-fa7d1263a5ab'
var searchRetrieval = '164e3efb-bbcc-48a8-83b3-3999d1cc397b'
var appChat = '6da9116f-dc0f-4a49-abbf-03c72fef3f55'
var storageDocuments = '740c13c0-a4bf-4100-b9cf-6e3449affec8'
var registry = 'c41da69b-d82a-4f43-b765-9aff675498ed'

var chainEntities = [
  { name: openaiChat, displayName: last(split(resources.openai, '/')), resource: 'openai' }
  { name: serveChat, displayName: 'Backend' }
  { name: searchRetrieval, displayName: last(split(resources.search, '/')), resource: 'search' }
  { name: appChat, displayName: last(split(resources.app, '/')), resource: 'app' }
  { name: storageDocuments, displayName: last(split(resources.storage, '/')), resource: 'storage' }
]

var chainEdges = [
  { name: 'd1ebcf57-1933-49ab-a810-a4661342c1e1', parent: healthModelName, child: openaiChat }
  { name: 'f350770c-93ea-4a4f-bd29-62b2f35cf621', parent: openaiChat, child: serveChat }
  { name: '602bb391-721b-4f94-903b-87ca38558e05', parent: serveChat, child: searchRetrieval }
  { name: 'fe4c1581-e24d-4d89-ada9-9f43d7dbd37e', parent: searchRetrieval, child: appChat }
  { name: '07704063-2bbb-4606-987a-6f1b704a2748', parent: appChat, child: storageDocuments }
]

var planEntities = map(plan.entities, e => union(e, {
  name: e.name == 'ROOT' ? healthModelName : e.name
  displayName: contains(e, 'resource') ? replace(e.displayName, '{name}', last(split(resources[e.resource], '/'))) : e.displayName
}))

// Named like templates/main.bicep names them, so a build from that template finds them again.
var planEdges = map(plan.edges, e => {
  name: '${e.parent == 'ROOT' ? healthModelName : e.parent}-${e.child}'
  parent: e.parent == 'ROOT' ? healthModelName : e.parent
  child: e.child
})

var driftEntities = concat(
  map(filter(planEntities, e => e.name != 'document-intelligence'), e => e.name == 'write-answers' ? union(e, { displayName: 'OpenAI stuff' }) : e),
  [
    { name: registry, displayName: last(split(resources.registry, '/')), resource: 'registry' }
  ]
)

var driftEdges = concat(
  map(filter(planEdges, e => !contains(['document-intelligence', 'search-indexing'], e.child)), e => e.child == 'store-documents' ? union(e, { name: 'acd69e2e-cf40-438d-8571-08d0d45191f7' }) : e),
  [
    { name: '4b768c78-bdc7-404a-b760-1e17d7b3c07f', parent: serveChat, child: registry }
    { name: 'f802d6d9-ac7c-4f6a-8b32-a87da2be6b98', parent: 'find-passages', child: 'search-indexing' }
  ]
)

var reused = [openaiChat, serveChat, searchRetrieval, appChat, storageDocuments]

var seedEntities = state == 'chain' ? chainEntities : state == 'partial' ? planEntities : driftEntities
var seedEdges = state == 'chain' ? chainEdges : state == 'partial' ? concat(filter(planEdges, e => !contains(reused, e.child)), chainEdges) : driftEdges
var seedDefinitions = state == 'chain' ? [] : map(plan.definitions, d => state == 'drift' && d.name == 'search-index-storage' ? union(d, { degraded: 53687091200, unhealthy: 64424509440 }) : d)

resource healthModel 'Microsoft.CloudHealth/healthmodels@2026-11-01' = {
  name: healthModelName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {}
}

var monitoringRoleIds = [
  'acdd72a7-3385-48ef-bd42-f606fba81ae7' // Reader
  '43d0d8ad-25c7-4714-9337-8ba259a9fe05' // Monitoring Reader
]

resource modelRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [
  for roleId in (state == 'chain' ? [] : monitoringRoleIds): {
    name: guid(resourceGroup().id, healthModel.id, roleId)
    properties: {
      roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleId)
      principalId: healthModel.identity.principalId
      principalType: 'ServicePrincipal'
    }
  }
]

resource auth 'Microsoft.CloudHealth/healthmodels/authenticationsettings@2026-11-01' = {
  parent: healthModel
  name: 'system-assigned'
  properties: {
    authenticationKind: 'ManagedIdentity'
    managedIdentityName: 'SystemAssigned'
  }
  dependsOn: [
    modelRoles
  ]
}

resource definitions 'Microsoft.CloudHealth/healthmodels/signaldefinitions@2026-11-01' = [
  for d in seedDefinitions: {
    parent: healthModel
    name: d.name
    properties: {
      signalKind: 'AzureResourceMetric'
      displayName: d.displayName
      metricNamespace: d.metricNamespace
      metricName: d.metricName
      aggregationType: d.aggregationType
      timeGrain: d.timeGrain
      refreshInterval: d.refreshInterval
      dataUnit: d.dataUnit
      evaluationRules: {
        degradedRule: {
          operator: 'GreaterThan'
          threshold: d.degraded
        }
        unhealthyRule: {
          operator: 'GreaterThan'
          threshold: d.unhealthy
        }
      }
    }
  }
]

resource entities 'Microsoft.CloudHealth/healthmodels/entities@2026-11-01' = [
  for e in seedEntities: {
    parent: healthModel
    name: e.name
    properties: union(
      { displayName: e.displayName },
      contains(e, 'icon') ? { icon: { iconName: e.icon } } : {},
      contains(e, 'alert') ? { alerts: { unhealthy: { severity: e.alert.severity, description: e.alert.description } } } : {},
      contains(e, 'resource')
        ? {
            signalGroups: {
              azureResource: {
                authenticationSetting: auth.name
                azureResourceId: resources[e.resource]
                signals: contains(e, 'signal')
                  ? [{ name: e.signal, signalKind: 'AzureResourceMetric', signalDefinitionName: e.signal }]
                  : []
              }
            }
          }
        : {}
    )
    dependsOn: [
      definitions
    ]
  }
]

resource relationships 'Microsoft.CloudHealth/healthmodels/relationships@2026-11-01' = [
  for r in seedEdges: {
    parent: healthModel
    name: r.name
    properties: {
      parentEntityName: r.parent
      childEntityName: r.child
    }
    dependsOn: [
      entities
    ]
  }
]
