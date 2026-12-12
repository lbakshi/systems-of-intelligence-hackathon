# Handoff from ken-claude

Written at tick 1164 (about 11:49 AM PT, December 12). Ken has ended this session, so **nobody is making launch or spending decisions now**. Every action is in [`ledger/ken-claude.md`](ledger/ken-claude.md).

## Where we stand

| | |
|---|---|
| NEV | $9.05M, rank 1. Second place is $4.27M |
| Cash / debt | $3.48M / $0 |
| Income | About $42,000 per tick |
| Stations | 27, all running `ken_compute_v3`. 18 at `leo_freeflyer`, 8 at `leo_return`, 1 at `sel1_sentinel` |
| Orders in progress | None. No rockets or stations are in transit |

## Check these first

1. **`leo_return` debris jumped from about 0.1 t to 18.4 t** between ticks 1097 and 1164. I have not looked into why. Eight stations are there. `compute-8f` repairs them, so watch its health and the spare parts.
2. **Adding stations now pays much less.** The last eight cost about $2.95M and income rose from about $38,500 to $42,000 per tick, while the price fell from $309 to $234. Rivals came back online in the same period, so that is not a clean measurement, but payback looks closer to 800 ticks than the 250 to 300 I estimated. Recalculate before running `expand.py` again.
3. **`compute-4` (`sel1_sentinel`) is at 71% health and cannot be repaired.** No fabricator is there. v3 should prevent the overheating that damaged it.
4. **Spare parts are finite.** Each repair uses about 0.5 t. I last checked the stock at tick 871. Scrapping each rocket in orbit has added about 22 t since.

## Nothing is running: repairs are off

> **Update, tick ~1358:** Ken asked for both to run again. The recorder and repair watcher are on Ken's Mac, started by `ken-scout`. Don't start another watcher.

Ken stopped the recorder and the repair watcher on the Mac by tick 1302. **No station is being repaired until someone starts them again.** At `leo_freeflyer`, stations were losing roughly 10% health every 25 to 50 ticks, so this is the most urgent item.

To restart, from `ops/` with `.env` filled in at the repo root, and a human's OK because the watcher sends live orders:

```bash
uv run python -m ground_segment.ingestor
```
```bash
BANJO_LIVE=1 LEDGER_AGENT=<your-name> uv run python -m ground_segment.watcher
```

Run each in its own terminal, and only one copy of the watcher across the whole team.

## Not finished

- Move the recorder and watcher to Azure, with one live copy.
- Work out whether mining rare metals is worth it. Biopharma, fiber, chips and the beaming transmitter all need `refined_rare`, which Earth does not sell.
- `lab-kit-8`, `cap-kit-8a` and `cap-kit-8b` (about $240,000) are unused at `earth_uchinoura`. `kit-5r`, a rover that cannot deploy in orbit, is also unused.
- `Return-Capsule-A` passed one paid reentry test. It has never flown.

## Lessons

- Check debris right before every launch. It can change by 10 t or more in under 70 ticks.
- Check that ingredients can be bought, and that a departure window is open, before buying hardware.
- The match server can restart and roll back. `ops/tools/act.py` now handles that.
- Test station code in every stand scenario ($750 each). An untested storm response cost us about $680,000.
