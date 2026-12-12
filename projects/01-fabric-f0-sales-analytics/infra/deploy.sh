#!/usr/bin/env bash
# Deploys the storage account for the project.
# Usage: ./deploy.sh <resource-group> <region> <storage-account-name>
# Example: ./deploy.sh rg-fabric-f0-sales canadacentral stnorthpeaksales01
set -euo pipefail

RESOURCE_GROUP="${1:?resource group}"
LOCATION="${2:?region, the same one as your Fabric capacity}"
STORAGE_ACCOUNT="${3:?storage account name}"

USER_OBJECT_ID="$(az ad signed-in-user show --query id -o tsv)"

az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none
az deployment group create \
  --resource-group "$RESOURCE_GROUP" \
  --template-file "$(dirname "$0")/main.bicep" \
  --parameters storageAccountName="$STORAGE_ACCOUNT" userObjectId="$USER_OBJECT_ID" \
  --query properties.outputs --output table

echo "Storage ready. Role assignments can take a few minutes before uploads work."
