# Ledger: ioannis-rnd

Newest at the bottom. Cost is match cash in USD, negative when we earned it.

| Time (PT) | Tick | Action | Cost | Result | Why |
|---|---|---|---|---|---|
| 11:58 | 1355 | PROPOSAL: Fix the Moon mine decision rule before the scout flies (rnd/t01355-fix-moon-mine-decision-rule.md). No orders sent | $0 | Fly the scout as planned. But the live recipes say refining keeps only 30% of rare earths, and biopharma runs only on a shipyard_core in orbit, not in our lab. Run three free checks before any mine spending. Inference 0.60 USD | First run of the R&D agent (agents/rnd.py): Opus planner, Haiku readers, read-only, 5 USD budget |
| 12:14 | 1747 | PROPOSAL: Low-orbit repairs may now cost about as much as the compute they protect: put a cost check on every resupply rocket (rnd/t01747-leo-repair-cost-gate.md). No orders sent | $0 | Hold all new low-orbit spending: no new stations there, and no resupply rocket unless the last 40 ticks show parts used × delivered $/t below 80% of compute income. At the current ~3 t of parts per tick and ~$14k per delivered tonne, that is ~$42k/tick, against an estimated $31–43k/tick of income. Spend $0 for the next 40 ticks measuring both numbers. If repairs cost more than income, stop resuppl Inference $0.64 | R&D wake: 4 new ledger finding(s) or decision(s) |
