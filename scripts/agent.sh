#!/usr/bin/env bash
# Run the cloud CFO agent. Usage: scripts/agent.sh <command>
#   deploy              build and deploy from infra/apps/cfo, in the mode app.json sets (advise)
#   mission <file>      override the mission without a deploy (picked up within a minute); "mission repo" goes back
#   mode <paused|dry_run|advise|live>   advise = real plan edits and ledger notes, no orders
#   budget <usd>        cap on total Claude spend
#   status | logs       logs also stay searchable in Log Analytics
#   journal             download the full saved history to data/agent-cloud/
#   trace [file]        write what the live CFO decided, ordered and got back, as one page
#   workflows           show every rocket's workflow states and the packet that proved each
set -euo pipefail
cd "$(dirname "$0")/.."

SUB=10257f10-9030-479b-ac35-20fdeb150055
RG=hack-rg
APP=banjo-cfo
STORAGE=banjoagent${SUB:0:8}   # the CFO's saved state
az() { command az "$@" --subscription "$SUB" 2> >(grep -v 'SyntaxWarning\|automatically appended' >&2); }
storage_key() { az storage account keys list -g $RG -n "$STORAGE" --query '[0].value' -o tsv; }
url() { echo "https://$(az containerapp show -g $RG -n $APP --query properties.configuration.ingress.fqdn -o tsv)/status"; }

case "${1:-}" in
deploy)
  # A restart cuts off a flight part-way.
  curl -fsS -m 20 "$(url)" 2>/dev/null | grep -qE '"flight": "' && [ "${2:-}" != --force ] && { echo "A flight is under way. Wait for it, or: scripts/agent.sh deploy --force"; exit 1; }
  curl -fsS -m 20 "$(url)" 2>/dev/null | grep -q '"mode": "live"' && [ "${2:-}" != --force ] && { echo "The CFO is live. Switch it to advise first, or: scripts/agent.sh deploy --force"; exit 1; }
  [ -f .env ] && { set -a; source .env; set +a; }
  docker info >/dev/null 2>&1 || { echo "Start Docker Desktop first"; exit 1; }
  az deployment group create -g $RG -n cfo-storage -f infra/apps/cfo/storage.bicep -p accountName="$STORAGE" -o none
  infra/deploy-app.sh cfo
  ;;
mission)
  if [ "${2:-}" = repo ]; then
    AZURE_STORAGE_KEY="$(storage_key)" az storage file delete --account-name "$STORAGE" -s agentdata -p mission.md -o none
    echo "mission: agents/missions/cfo.md, as deployed"; exit
  fi
  [ -s "${2:-}" ] || { echo "usage: scripts/agent.sh mission <non-empty file>"; exit 1; }
  AZURE_STORAGE_KEY="$(storage_key)" az storage file upload --account-name "$STORAGE" -s agentdata --source "$2" -p mission.md -o none
  echo "mission overridden until: scripts/agent.sh mission repo"
  ;;
mode)
  case "${2:-}" in paused | dry_run | advise | live) ;; *) echo "usage: scripts/agent.sh mode paused|dry_run|advise|live"; exit 1 ;; esac
  if [ "$2" != paused ]; then
    have="$(az containerapp show -g $RG -n $APP --query "properties.configuration.secrets[].name" -o tsv)"
    [ -n "$have" ] || { echo "Azure didn't answer the settings check. Mode not changed; run this again."; exit 1; }
    grep -qx anthropic-api-key <<<"$have" || { echo "The deployed agent has no ANTHROPIC_API_KEY. Add it to .env and run: scripts/agent.sh deploy"; exit 1; }
    grep -qx cfo-github-token <<<"$have" || { echo "The deployed agent can't reach the GitHub ledger. Add CFO_GITHUB_TOKEN to .env and run: scripts/agent.sh deploy"; exit 1; }
  fi
  az containerapp update -g $RG -n $APP --set-env-vars AGENT_MODE="$2" -o none
  echo "mode: $2"
  ;;
budget)
  [[ "${2:-}" =~ ^[0-9]+$ ]] || { echo "usage: scripts/agent.sh budget <usd>"; exit 1; }
  az containerapp update -g $RG -n $APP --set-env-vars AGENT_MAX_USD="$2" -o none
  echo "Claude budget: \$$2"
  ;;
journal)
  mkdir -p data/agent-cloud
  AZURE_STORAGE_KEY="$(storage_key)" az storage file download-batch --account-name "$STORAGE" -s agentdata -d data/agent-cloud --pattern "*.jsonl" -o none
  echo "saved to data/agent-cloud/"
  ;;
workflows)
  mkdir -p data/agent-cloud
  AZURE_STORAGE_KEY="$(storage_key)" az storage file download --account-name "$STORAGE" -s agentdata -p workflows.jsonl --dest data/agent-cloud/workflows.jsonl -o none
  uv run python -m agents.workflows data/agent-cloud/workflows.jsonl
  ;;
trace)
  "$0" journal >/dev/null
  uv run python -m agents.trace data/agent-cloud "${2:-docs/mission-trace.md}"
  ;;
status) curl -fsS "$(url)"; echo ;;
logs) az containerapp logs show -g $RG -n $APP --follow --tail 50 ;;
*) sed -n '2,11p' "$0"; exit 1 ;;
esac
