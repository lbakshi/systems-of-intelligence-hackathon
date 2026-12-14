// The CFO's own storage: its journal, spending record, flights and workflows. Kept apart from the shared
// `lakedata` share because these files steer an agent that can spend match cash.
param location string = resourceGroup().location
param accountName string
param envName string = 'banjo-env'

resource env 'Microsoft.App/managedEnvironments@2024-03-01' existing = { name: envName }

resource account 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: accountName
  location: location
  kind: 'StorageV2'
  sku: { name: 'Standard_LRS' }
  properties: { minimumTlsVersion: 'TLS1_2', allowBlobPublicAccess: false, supportsHttpsTrafficOnly: true }

  resource files 'fileServices' existing = {
    name: 'default'
    resource share 'shares' = { name: 'agentdata' }
  }
}

resource mount 'Microsoft.App/managedEnvironments/storages@2024-03-01' = {
  parent: env
  name: 'cfo-agent-data'
  properties: {
    azureFile: { accountName: account.name, accountKey: account.listKeys().keys[0].value, shareName: account::files::share.name, accessMode: 'ReadWrite' }
  }
}
