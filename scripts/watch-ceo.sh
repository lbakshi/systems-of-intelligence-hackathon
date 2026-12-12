#!/usr/bin/env bash
# Show what the Claude Code CEO did in its latest (or Nth latest) cycle, from its transcript on the file share.
#   scripts/watch-ceo.sh            # latest cycle
#   scripts/watch-ceo.sh 2          # the one before
#   scripts/watch-ceo.sh journal    # the CEO's journal
#   scripts/watch-ceo.sh tasks      # spawned agents (task, status, cost)
set -euo pipefail
RG="${AZURE_RESOURCE_GROUP:-hack-rg}"
SA=$(az storage account list -g "$RG" --query "[?starts_with(name,'banjolake')].name|[0]" -o tsv)
KEY=$(az storage account keys list -g "$RG" -n "$SA" --query "[0].value" -o tsv)
TMP=$(mktemp -d)
get() { az storage file download --account-name "$SA" --account-key "$KEY" --share-name lake-data --path "$1" --dest "$2" -o none 2>/dev/null; }
case "${1:-1}" in
  journal) get ceo/journal.md "$TMP/j.md" && cat "$TMP/j.md"; exit ;;
  tasks)
    for t in $(az storage directory list --account-name "$SA" --account-key "$KEY" --share-name lake-data --name ceo/tasks --query "[].name" -o tsv | sort | tail -12); do
      get "ceo/tasks/$t/meta.json" "$TMP/m.json" && jq -r '"\(.id)  \(.status)  $\(.cost_usd // 0)  \(.task[:110])"' "$TMP/m.json"
    done; exit ;;
esac
N="${1:-1}"
LOG=$(az storage file list --account-name "$SA" --account-key "$KEY" --share-name lake-data --path ceo/logs --query "[].name" -o tsv | sort | tail -n "$N" | head -1)
get "ceo/logs/$LOG" "$TMP/c.jsonl"
echo "== $LOG"
python3 - "$TMP/c.jsonl" <<'PY'
import json, sys
for line in open(sys.argv[1]):
    try:
        e = json.loads(line)
    except json.JSONDecodeError:
        continue
    t = e.get("type")
    if t == "assistant":
        for b in e["message"]["content"]:
            if b["type"] == "text":
                print("SAYS:", b["text"][:600].replace("\n", " "))
            elif b["type"] == "tool_use":
                print("DOES:", b["name"], json.dumps(b["input"])[:300])
    elif t == "user" and isinstance(e["message"]["content"], list):
        for b in e["message"]["content"]:
            if b.get("type") == "tool_result":
                c = b.get("content")
                c = c if isinstance(c, str) else json.dumps(c)
                print("  ->", ("ERROR " if b.get("is_error") else "") + c[:220].replace("\n", " "))
    elif t == "result":
        print(f"END: {e.get('subtype')}, {e.get('num_turns')} turns, ${e.get('total_cost_usd') or 0:.2f}\n", str(e.get("result"))[:1500])
PY
