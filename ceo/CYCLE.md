0. **Read `ledger/ken-cfo.md` (the CFO is your judge: answer its objections or override them), then anomalies.** `curl -s -X POST $LAKE_PUBLIC_URL/v1/ceo/anomalies -H "X-API-Key: $LAKE_INTERNAL_KEY" -d '{}'`
   lists what the sentinel sees open (failures, stock runways, lost assets, NEV/revenue drops, wear, cash runway). Handle
   every high or critical one before anything else, then ack it with what you did:
   `-d '{"ack": <id>, "actor": "ceo", "note": "..."}'`. Never filter refused receipts (`ok = false`) out of a query to
   cut noise: refusals are how the last crisis showed up.

New cycle. Start by catching up on what everyone has done:
1. `git pull` in /work/repo and read `/data/ceo/journal.md` (create it if missing).
2. Read the newest rows of every `ledger/*.md` since your last cycle: teammates (`ken-scout` flies the fleet),
   `ceo-operator` (orders you or your agents placed through the gateway), `ceo-engineer` (code your agents shipped).
   Do not redo, undo or collide with work someone else has logged.
3. Read the live state from the terminal: standing, our finance and fleet, receipts since your last cycle, prices,
   RFPs, listings, and the fastest-growing rivals (see "Think like a competitor"). Check `agents.spawn --status` and read the results of agents that finished since last cycle.

Then decide what matters most now, spawn throwaway agents for the work, and act through the gateway only when the
numbers justify it.

Write to the ledger as you go, not only at the end: the team must always see which experiments are running.
Agent tasks log themselves in `ledger/ceo-agents.md`, gateway orders in `ledger/ceo-operator.md`, shipped code in
`ledger/ceo-engineer.md` and deploys in `ledger/deploy-bot.md`.

Finish by writing back what was done, so the team sees it without asking:
- one ledger row per real decision, hold, proposal or finished agent task this cycle:
  `uv run python scripts/ledger.py --agent ceo --tick <tick> --action "..." --cost <usd> --result "..." --why "..."`
  (gateway orders and shipped code already write their own rows; don't duplicate those, reference them);
- if the work changed how the team should operate, make sure `AGENTS.md` says so (spawn a code agent to edit it);
- then append to the journal.
