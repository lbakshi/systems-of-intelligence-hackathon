#!/usr/bin/env bash
# Alert the moment another team interacts with the Banjoberg Terminal.
#   set -a; source .env; set +a; scripts/watch-banjoberg.sh [--until-sale] [seconds=86400]
# Polls the terminal's alerts table every 15 s. Each new alert is printed and, on macOS, shown as a
# notification (sales also speak). With --until-sale it exits 0 on the first purchase.
set -euo pipefail
: "${LAKE_PUBLIC_URL:?}" "${LAKE_INTERNAL_KEY:?}"
UNTIL_SALE=0; [ "${1:-}" = "--until-sale" ] && { UNTIL_SALE=1; shift; }
END=$(( $(date +%s) + ${1:-86400} ))
q() { curl -fsS --max-time 20 -X POST "$LAKE_PUBLIC_URL/v1/query" -H "X-API-Key: $LAKE_INTERNAL_KEY" -d "$1"; }
LAST=$(q '{"db":"private","sql":"SELECT COALESCE(max(id),0) FROM alerts"}' | jq -r '.rows[0][0]')
echo "$(date +%H:%M:%S) watching (alerts so far: $LAST)"
while [ "$(date +%s)" -lt "$END" ]; do
  sleep 15
  ROWS=$(q "{\"db\":\"private\",\"sql\":\"SELECT id, kind, message FROM alerts WHERE id > $LAST ORDER BY id\"}" 2>/dev/null | jq -c '.rows[]?' || true)
  [ -z "$ROWS" ] && continue
  while IFS= read -r row; do
    LAST=$(jq -r '.[0]' <<<"$row"); KIND=$(jq -r '.[1]' <<<"$row"); MSG=$(jq -r '.[2]' <<<"$row")
    echo "$(date +%H:%M:%S) [$KIND] $MSG"
    if command -v osascript >/dev/null; then
      osascript -e "display notification \"${MSG//\"/}\" with title \"Banjoberg Terminal: $KIND\" sound name \"Glass\"" || true
      [ "$KIND" = "purchase" ] && say "Banjoberg sale" || true
    fi
    if [ "$KIND" = "purchase" ] && [ "$UNTIL_SALE" = 1 ]; then echo "SALE DETECTED"; exit 0; fi
  done <<<"$ROWS"
done
echo "watch window ended"
