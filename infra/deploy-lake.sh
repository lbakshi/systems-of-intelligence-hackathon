#!/usr/bin/env bash
# Deploy (or update) the Banjo Data Lake to Azure Container Apps in hack-rg.
#
#   az login --tenant <tenant>; az account set --subscription <sub>
#   set -a; source .env; set +a        # needs SPACERACE_API_TOKEN, LAKE_ADMIN_TOKEN
#   infra/deploy-lake.sh
#
# Idempotent. Pass 1 creates registry/storage/environment, then the image is built and
# pushed locally (az acr build is disabled on free trials), then pass 2 creates the app.
set -euo pipefail
cd "$(dirname "$0")/.."

RG="${AZURE_RESOURCE_GROUP:-hack-rg}"
TAG="lake:$(date -u +%Y%m%d-%H%M%S)"
: "${SPACERACE_API_TOKEN:?put it in .env}"
: "${LAKE_ADMIN_TOKEN:?generate one: openssl rand -hex 24 >> .env as LAKE_ADMIN_TOKEN=...}"

echo "== pass 1: registry, storage, environment"
ACR=$(az deployment group create -g "$RG" -n lake-base -f infra/lake.bicep \
  --query properties.outputs.acrName.value -o tsv)

echo "== build + push $TAG to $ACR"
az acr login -n "$ACR"
SERVER=$(az acr show -n "$ACR" --query loginServer -o tsv)
docker build --platform linux/amd64 -f infra/lake.Dockerfile -t "$SERVER/$TAG" .
docker push "$SERVER/$TAG"

echo "== pass 2: container app"
URL=$(az deployment group create -g "$RG" -n lake-app -f infra/lake.bicep \
  -p deployApp=true image="$TAG" \
     spaceraceApiToken="$SPACERACE_API_TOKEN" adminToken="$LAKE_ADMIN_TOKEN" anthropicApiKey="${ANTHROPIC_API_KEY:-}" ceoGithubToken="${CEO_GITHUB_TOKEN:-}" internalKey="${LAKE_INTERNAL_KEY:-}" alertWebhook="${LAKE_ALERT_WEBHOOK:-}" \
  --query properties.outputs.lakeUrl.value -o tsv)

echo "Banjo Data Lake: $URL"
echo "Add to .env:  LAKE_PUBLIC_URL=$URL"
curl -fsS --retry 10 --retry-delay 6 --retry-all-errors "$URL/status"; echo
