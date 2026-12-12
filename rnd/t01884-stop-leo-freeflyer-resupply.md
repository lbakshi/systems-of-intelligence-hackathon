# Stop resupplying leo_freeflyer: each $2M parts run buys back about $20k/tick of income but costs about $27k/tick

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 1884. Woken by: 1 new ledger finding(s) or decision(s). No orders were sent; a human decides.

**Recommendation:** Approve no more spare-parts rockets to leo_freeflyer while its debris is above ~50 t (now 115 t, collision risk 100%). Keep resupplying leo_return (13.8 t, falling) only when its parts run out. Estimated saving is about $7k/tick plus the crash risk. Expected loss: freeflyer's 21 stations, which are worth well under $1.5M on the books.

## Recommendation
**No more parts rockets to `leo_freeflyer`** until its debris is below ~50 t. Keep supplying `leo_return` when it needs it. Spend $0 extra this wake.

## Numbers (estimates, inputs shown)
- **Resupply spend so far.** From the ledger: heavy-14 to heavy-20 between ticks 1611 and 1780 cost $6.0M in about 270 ticks, which is **~$22k/tick**. The last freeflyer run (heavy-19 and heavy-20) cost **$2.01M**. Parts ran out again in about 74 ticks: 135 repairs were refused by tick 1854, worst health 19%. That makes **~$27k/tick** for freeflyer alone.
- **What reviving freeflyer earns.** I assume ~3.3 PFLOP per station. That comes from about 100 units across 30 stations at tick 1656, and is unverified. On that basis, freeflyer's 21 stations make ~70 units. Our other stations make ~26 units.
- From the demand_curve tool: today the price is $441 and we earn ~$11.5k/tick. If we add 70 units, the price falls to $331 and we earn ~$31.7k/tick. **That is +$20k/tick**, because the extra supply lowers the price we get on every unit we sell.
- **Net result of resupplying: about −$7k/tick**, before counting losses at 100% collision risk.
- **What we lose by stopping.** Stations are a small part of NEV: all our infrastructure is booked at $1.55M, out of $20.9M NEV, and a wreck keeps 5%. Cash is $18.8M and counts in full. NEV fell from $25.1M (tick 1820) to $20.9M (tick 1884) while we kept spending on resupply.
- **Upside of stopping.** World compute supply fell from 188 to 75 between ticks 1825 and 1848, and the price rose from $274 to $409. Every unit still running at `leo_return` and `sel1_sentinel` now earns ~50% more.
- **Worst case.** Freeflyer debris falls fast and the stations could have been saved. At most that costs ~$20k/tick of income until we decide to resupply again. That is a reversible delay, not a loss.

## Checklist
1. **Server sells the ingredients?** Not relevant: this memo is about stopping spending. Parts and avionics have been bought many times.
2. **Built on Earth?** Not relevant.
3. **Departure window?** Not relevant. Resupply to `leo_return` stays possible with the proven Heavy.
4. **Has each step worked once?** Yes. Resupply works. The trouble is what it costs compared with the income it saves.
5. **Pays back?** No. Resupplying freeflyer at 115 t debris loses ~$7k/tick on the estimates above.

## Still unknown (cheapest test)
- **Our actual PFLOP per station and per orbit.** The lake does not store our revenue over time. Test: ops logs `orbital_compute_revenue_usd` every 10 ticks for the next 40 ticks. Free.
- **Whether a damaged station still produces.** The physics spec gives no link between health and output, and says a station is wrecked at ≤5% health. The same 40-tick log will show it.
- **Whether debris fades on its own.** Freeflyer dropped from 154 t to 115 t; the spec does not say. Recheck it in 40 ticks. If it is under 50 t, rerun this sum.
- **Rival compute supply.** If the drop to 75 was rivals losing stations too, our share is bigger than 26 units and stopping costs less than shown.

