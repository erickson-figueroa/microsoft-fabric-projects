#!/usr/bin/env bash
# Deletes the project resource group (storage account and files).
# The F0 capacity is paused or deleted from the Azure portal (see docs/cost-control.md).
# Usage: ./teardown.sh <resource-group>
set -euo pipefail
RESOURCE_GROUP="${1:?resource group}"
read -r -p "Delete resource group $RESOURCE_GROUP and everything in it? Type yes: " answer
[ "$answer" = "yes" ] || { echo "Cancelled"; exit 0; }
az group delete --name "$RESOURCE_GROUP" --yes --no-wait
echo "Deletion started."
