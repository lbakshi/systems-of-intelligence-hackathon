# Low-orbit repairs may now cost about as much as the compute they protect: put a cost check on every resupply rocket

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 1747. Woken by: 4 new ledger finding(s) or decision(s). No orders were sent; a human decides.

**Recommendation:** Hold all new low-orbit spending: no new stations there, and no resupply rocket unless the last 40 ticks show parts used × delivered $/t below 80% of compute income. At the current ~3 t of parts per tick and ~$14k per delivered tonne, that is ~$42k/tick, against an estimated $31–43k/tick of income. Spend $0 for the next 40 ticks measuring both numbers. If repairs cost more than income, stop resupplying leo_freeflyer (128 t debris) first and keep leo_return (51 t) running.

## Recommendation

**Low-orbit compute may no longer pay for its own repairs. Put a check in front of every resupply rocket, and measure for 40 ticks before buying another.**

| Number | Value | Source |
|---|---|---|
| Debris now | leo_freeflyer **128 t**, leo_return **51 t**, both at 100% collision risk. Was 2–3 t at tick 1300 | catalog nodes, tick 1747 |
| Why it keeps rising | Orbital collisions add 8–14 t each. 7 of them since tick 1620 | lake `shocks` |
| Parts used | About **3 t per tick**. 233 repairs in 60 ticks | ken-scout ledger, ticks 1697 and 1734 |
| Delivered cost of parts | About **$14k/t** (heavy-17: $741k for 52 t; heavy-14: $648k for 50 t). Avionics about **$79k/t** (heavy-15/16: $1.89M for 24 t). Earth list price is only $3.6k/t, so the launch is most of the cost | ledger, spot prices |
| Repair cost per tick | 3 t × $14k ≈ **$42k/tick**, before any avionics | estimate |
| Compute income | **$31–43k/tick** (estimate). Low end: cash rose $10.8M from tick 1300 to 1747, with ~$4M spent. High end: about 174 units at $248 | estimate |
| Value of one station at the margin | About 6.2 units × $248 = $1,540 gross. Its supply also lowers the price on our other ~168 units by about $700/tick, so the net is **about $840/tick**. Repairs cost about 0.09 t/tick ($1,260) per station at 1.8% wear per tick | estimate. Demand formula P = 620/(1+0.65·S/96.55) |

**Spent on resupply since tick 1611:** $3.28M over 136 ticks, about $24k per tick, and the rate is rising with debris.

**Worst case if we keep resupplying blindly:** about $42k/tick of rockets, roughly $3.5M per 80 ticks, keeps a fleet whose income is no higher. If debris keeps growing, that cost grows too.

**Worst case if we stop:** a wreck keeps 5% of its value. Infrastructure is $5.38M across about 28 stations, so we would lose up to about $180k of NEV per station, plus its income. That is why the rule below stops resupply one orbit at a time, and only on measured numbers.

## What to do

1. **Now, $0:** have the repair watcher log, every tick, the tonnes of parts used per orbit and the compute revenue. After 40 ticks, compute *cost per tick* = tonnes per tick × $14k (or $79k for avionics), and compare it with income for each orbit.
2. **Gate:** buy a resupply rocket only if that orbit's repair cost is under 80% of the income its stations earn.
3. **If an orbit fails the gate:** stop resupplying it. Start with leo_freeflyer, which has 2.5× the debris of leo_return. Let its stations run on the parts already there.
4. **Cut the delivered $/t (to check):** fly only parts, not silicon. Use the biggest load per rocket. Repair before damage passes the avionics threshold, since avionics cost about 5× as much per tonne. ⚠ The threshold is unclear: 7b/7c/7d were asked for avionics at 86% health, while others were repaired without avionics at 67–73%.
5. **No new compute stations in low orbit.** The game plan already said so. This makes it firm.
6. **Long term (study only):** move compute to a clean orbit. meo_ring has 0.8 t debris and 1.4% risk, but our solver puts leo_freeflyer→meo_ring at about **7.1 km/s** (best departure tick 1840, 4 h flight). Heavy-A has about 4.3 km/s, so this needs a new rocket design or refuelling in space. geo_ring (3.7 t, 5.75%) is the fallback. Do not buy hardware for this until a design exists.

## Checklist (game plan)

1. **Will the server sell every ingredient?** Parts and avionics: yes, already bought and delivered. Nothing new is being bought.
2. **Can it be built on Earth?** Not applicable. The first step is measurement only.
3. **Affordable window?** Low orbit: every tick. MEO: 7.1 km/s (estimate), not affordable with current rockets.
4. **Has each step worked once?** Resupply and repair: yes, several times. Migrating to MEO: never tried.
5. **Pays back?** That is the question. On today's estimates, keeping low orbit running roughly breaks even. The 40-tick measurement decides it, at no cost.

## Still unknown

- ⚠ Exact compute income per tick now. The lake leaderboard shows cash = 0 for our rows. Test: the watcher log, free.
- ⚠ Whether "3 t per tick" is steady or was a catch-up batch after resupply. Test: same log.
- ⚠ Whether debris ever decays or can be cleared. The physics docs have no debris model. The second probe (heavy-12, still at leo_return after the failed Moon burn) could test "clears 0.08 t/tick". That is small against 8–14 t per collision.
- ⚠ Whether scrapping rockets in orbit adds debris as well as spare parts. If it does, our resupply method is feeding the problem. Test: compare node debris just before and after the next scrap.
- What the Moon scout should do now that its burn failed. Not covered here.

