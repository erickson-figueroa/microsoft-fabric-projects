// Azure resources for the F0 sales analytics project.
// Creates an ADLS Gen2 storage account with a container for the raw Parquet files and gives your user
// the data role it needs to upload files and to create the OneLake shortcut.
// The Fabric F0 capacity itself is created in the Azure portal (see docs/f0-capacity-setup.md).

@description('Azure region for the storage account. Use the same region as your Fabric capacity.')
param location string = resourceGroup().location

@description('Globally unique storage account name: 3 to 24 lowercase letters and numbers.')
@minLength(3)
@maxLength(24)
param storageAccountName string

@description('Object ID of the user who uploads the files and creates the shortcut.')
param userObjectId string

@description('Container that holds the raw Parquet files.')
param containerName string = 'sales-raw'

// Storage Blob Data Contributor: read, write and list blobs.
var blobDataContributorRoleId = 'ba92f5b4-2d11-453d-a403-e96b0029c9fe'

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageAccountName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true              // hierarchical namespace = ADLS Gen2
    accessTier: 'Hot'
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false     // Microsoft Entra ID only, no account keys
  }
  tags: {
    project: 'fabric-f0-sales-analytics'
    owner: 'onecore-data'
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storage
  name: 'default'
}

resource container 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobService
  name: containerName
  properties: {
    publicAccess: 'None'
  }
}

resource userDataRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  scope: storage
  name: guid(storage.id, userObjectId, blobDataContributorRoleId)
  properties: {
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', blobDataContributorRoleId)
    principalId: userObjectId
    principalType: 'User'
  }
}

output storageAccountName string = storage.name
output dfsEndpoint string = storage.properties.primaryEndpoints.dfs
output containerName string = container.name
