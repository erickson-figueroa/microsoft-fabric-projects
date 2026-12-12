#!/usr/bin/env bash
# Uploads the generated Parquet files to the raw container, keeping the folder layout
# (regions/, salespeople/, customers/, products/, sales/).
# Usage: ./upload_data.sh <storage-account-name> [container]
set -euo pipefail

STORAGE_ACCOUNT="${1:?storage account name}"
CONTAINER="${2:-sales-raw}"
SOURCE="$(dirname "$0")/../data-generator/output"

[ -d "$SOURCE" ] || { echo "Run data-generator/generate_sales_data.py first"; exit 1; }

az storage blob upload-batch \
  --account-name "$STORAGE_ACCOUNT" \
  --destination "$CONTAINER" \
  --source "$SOURCE" \
  --auth-mode login \
  --overwrite \
  --output none

az storage blob list --account-name "$STORAGE_ACCOUNT" --container-name "$CONTAINER" \
  --auth-mode login --query "[].name" --output tsv
