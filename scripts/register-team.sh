#!/usr/bin/env bash
# Register Banjo Aeronautics on the Space Race match server (run ONCE per team).
# Usage:
#   SPACERACE_API_URL=https://<match-server> PASSCODE=<discord-passcode> \
#   TEAM_EMAIL=lead@example.com MEMBERS="Alice,Bob,Carol" bash scripts/register-team.sh
# Writes the returned sr-... token to .env (gitignored). Share the token with teammates via DM / password manager, never git.
set -euo pipefail
: "${SPACERACE_API_URL:?set SPACERACE_API_URL (from Discord)}"
: "${PASSCODE:?set PASSCODE (enrollment passcode from Discord)}"
: "${TEAM_EMAIL:?set TEAM_EMAIL}"
: "${MEMBERS:?set MEMBERS as comma-separated names}"
TEAM_NAME="${TEAM_NAME:-Banjo Aeronautics}"
SPACERACE_API_URL="${SPACERACE_API_URL%/}"

repo_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
if grep -qs '^SPACERACE_API_TOKEN=sr-' "$repo_root/.env"; then
  echo "A token already exists in .env. The team is probably registered; check it with:" >&2
  echo "  source .env && curl -fsSL -H \"Authorization: Bearer \$SPACERACE_API_TOKEN\" \"\$SPACERACE_API_URL/v1/company/whoami\" | jq ." >&2
  exit 1
fi

body=$(jq -n --arg name "$TEAM_NAME" --arg email "$TEAM_EMAIL" --arg members "$MEMBERS" --arg passcode "$PASSCODE" \
  '{name:$name, email:$email, members:($members | split(",") | map(gsub("^\\s+|\\s+$";""))), passcode:$passcode}')

resp=$(curl -fsSL -X POST -H "Content-Type: application/json" -d "$body" "$SPACERACE_API_URL/v1/register")
token=$(jq -er '.token' <<< "$resp")
jq 'del(.token)' <<< "$resp"

umask 077
{
  echo "SPACERACE_API_URL=$SPACERACE_API_URL"
  echo "SPACERACE_API_TOKEN=$token"
} >> "$repo_root/.env"
echo "Saved SPACERACE_API_URL and SPACERACE_API_TOKEN to .env (gitignored)."
