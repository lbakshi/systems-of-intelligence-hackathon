# Ledger: john-crisis

Newest at the bottom. Cost is match cash in USD, negative when we earned it.

| Time (PT) | Tick | Action | Cost | Result | Why |
|---|---|---|---|---|---|
| 12:05 | 1579 | DECISION: started the crisis management monitor (agents/crisis.py) on John's Mac. Sends no orders | $0 | Every 20 ticks it reads the free stream, catalog, leaderboard and macro feed. Critical alerts: repairs falling behind, station dying or lost, repair station down, overheating, fleet under half power, NEV down 2% in 60 ticks, lead lost. Critical alerts are logged in this file. At tick 1579 all 30 stations are at full power; compute-4 is stable at 71%; a solar flare is active | John asked for a safety agent. Repairs were off from tick 1302 to about 1358 with nothing to raise the alarm |
| 12:06 | 1610 | ALERT (repairs_behind). No orders sent | $0 | Repairs are not keeping up: compute-8a, compute-8b, compute-8c, compute-9a, compute-9b, compute-9c, compute-9h under 85% where a repair station is present. The repair watcher may be down or out of spare parts. | Plan: **What's happening:** Repairs at `leo_return` are failing because structural parts are nearly gone (0.08 t on hand, 0.94 to 1.16 t needed per repair). Seven stations there are under 85% (compute-8a is lowest at 64%). Debris at `leo_return` is 64.4 t, up from 18.4 t in the handoff. Income is still fine: NEV is flat at about $23.58M and we're rank 1. **Likely cause:** Heavy debris is wearing the sta |
| 12:07 | 1633 | ALERT (station_dying, station_lost). No orders sent | $0 | Below 50% health: compute-8a, compute-8b, compute-8c, compute-9a, compute-9h. A wreck is worth 5% of a working station. Lost since tick 1610: heavy-14. | Crisis monitor rule fired |
| 12:08 | 1657 | ALERT (nev_drop). No orders sent | $0 | NEV fell $892,989 (3.8%) in 68 ticks, to $22,692,041. | Crisis monitor rule fired |
