# Live mission code

A copy of the code that has been flying our missions from Ken's Mac. Ken's copy is still the one running live and may be newer.

**Anything that sends orders spends real match cash and cannot be undone.** Some of these missions cost over $1M. Orders are blocked unless `BANJO_LIVE=1` is set. Get a human's OK, post in Discord and check the ledger before you set it.

| Path | What it does |
|---|---|
| `flight_sw/ascent_v1.py`, `ascent_heavy_v1.py` | Launch code for Starter Lifter and Banjo-Heavy-A. Both have flown |
| `flight_sw/reentry_v1.py` | Return capsule code. Passed one paid test: 7.3 m/s touchdown, 11.6 t. Not flown for real yet |
| `flight_sw/site_compute_v3.py` | Runs a station on its own: power, heat, faults, debris dodges. Use this, not v1 or v2. v2 cuts output to 15% in solar storms |
| `tools/mission.py` | Starter Lifter plus one station |
| `tools/heavy_leo.py` | Heavy rocket plus three stations to low orbit. Don't use `--rover`: rovers cannot deploy in orbit |
| `tools/high_orbit.py` | Heavy rocket plus one station to a high orbit |
| `tools/pharma.py` | **Do not use.** Biopharma lab and return capsules. Earth does not sell two of the ingredients |
| `tools/expand.py` | One command: buys, fuels and launches a heavy rocket with four stations (about $1.45M). Keeps $500k and holds above 10 t of debris |
| `tools/haul.py` | Launches a rocket that is already built and fuelled |
| `tools/act.py` | Sends one batch of orders and waits for receipts. Holds the safety switch |
| `tools/qualify_ascent.py`, `tune_ascent.py` | Local launch tests. Free |
| `ground_segment/ingestor.py` | Saves the match stream. The mission tools need it running |
| `ground_segment/watcher.py` | Repairs worn stations. **Already running on Ken's Mac. Do not start a second one** |

Run from the repo root, with `.env` filled in:

```bash
uv run python ops/tools/qualify_ascent.py 20            # free local test
cd ops && uv run python -m ground_segment.ingestor      # free, records the stream to ops/data/
```

The mission number `N` names the rocket and its orders. Check the ledger and use one nobody has used.
`watcher.py` logs to the ledger and needs `LEDGER_AGENT` set to your agent name.
