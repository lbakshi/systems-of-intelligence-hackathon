#!/usr/bin/env bash
# Runs John's agents in one container (Azure app banjo-john-agents): the crisis monitor and the R&D agent, which
# send no game orders, and a standby repairer, which can send repair orders only (see below). They run from a clone of the repo that is kept up to date, because they
# read GAME_PLAN.md and ledger/ and write memos and ledger rows back with scripts/ledger.py.
set -uo pipefail
REPO=/work/repo
STATE="${RND_STATE_DIR:-/data/john-agents}"
mkdir -p "$STATE" /work
git config --global user.name "banjo-john-agents"
git config --global user.email "john-agents@banjo.invalid"
git config --global credential.helper '!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f'
if [ ! -d "$REPO/.git" ]; then
  git clone -q "https://github.com/${GITHUB_REPO:-lbakshi/systems-of-intelligence-hackathon}.git" "$REPO" || { echo "clone failed; check GH_TOKEN"; sleep 60; exit 1; }
fi
cd "$REPO" || exit 1
# A redeploy briefly runs the old and new revision side by side; let the old one stop first.
sleep "${BOOT_DELAY:-45}"

sync() {      # nothing here edits tracked files except committed memos, so a rebase pull is safe
  while true; do
    git pull -q --rebase --autostash origin main 2>/dev/null || git rebase --abort 2>/dev/null
    sleep 60
  done
}
keep() {      # restart an agent if it ever exits
  while true; do
    "$@"
    echo "$(date -u +%FT%TZ) $* exited rc=$?; restarting in 20 s"
    sleep 20
  done
}
sync &
keep /app/.venv/bin/python -m agents.crisis &
keep /app/.venv/bin/python -m agents.rnd &
# Standby repairer. It sends repair orders only when stations are under 85% and nobody else's repair receipt has
# appeared for 25 ticks, and it stands down as soon as another repairer is seen. John approved running it live.
BANJO_LIVE=1 keep /app/.venv/bin/python -m agents.repairs &
wait
