# The first eml4_shipyard group pays back in about 230 ticks. Approve a second group now and make a third depend on what i

> **Proposal only.** Written by the R&D agent (claude-opus-5-5 with claude-haiku-5-5 specialists) at tick 2287. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Approve a second eml4_shipyard group (2 Compute-High-1 + 1 Compute-Fab-1, same three-launch plan, about $2.3M). Expected gain is about +$8k/tick, so it pays back in about 280 ticks plus transit. Approve a third group (about +$6k/tick) only if the second shows at least $6k/tick extra over 60 ticks and the compute price stays at or above $300. Stop at the fourth, where the price reaches the $250 floor.

## Recommendation
**Fly a second identical group to `eml4_shipyard` now, at about $2.3M.** Make a third group depend on what the second earns. Don't plan a fourth.

| | Group 1 (measured) | Group 2 (estimate) | Group 3 (estimate) | Group 4 (estimate) |
|---|---|---|---|---|
| Cost | $2.29M (ledger, tick 2218) | ~$2.3M | ~$2.3M | ~$2.3M |
| Extra income per tick | **~$9.8k** (NEV slope) | ~$8.1k | ~$6.4k | ~$5k |
| Compute price after | $360 (now) | ~$312 | ~$278 | ~$250, the stop line |
| Payback | ~234 ticks | ~280 ticks + ~50 transit | ~360 + 50 | ~460 + 50 |

**What was measured.** I used Banjo's NEV slope from the Banjoberg leaderboard:
- Before the group, ticks 2109–2175: **$14.2k/tick**.
- After it arrived, ticks 2224–2273: **$24.0k/tick**.
- The difference, about $9.8k/tick, is the group's net gain after the price drop on our older stations.

**How the estimates were made.** At the same moment, world compute supply rose from 61 to 109 PFLOP-tick and the price fell from $443 to $360. No rival's NEV or utility revenue moved much over ticks 2208–2273. So I assume most of the new supply is ours, about 37 units from the two Compute-High-1 stations. That is an inference and is not verified. The `demand_curve` tool, with our supply set to 78 units and 37 added, puts our income at $27.7k now and $35.9k after group 2, with the price at $312. Groups 3 and 4 are worked out by hand with the same formula.

**Worst case.** Suppose a rival adds supply at the same time and the price drops to $250. Group 2 would then add perhaps $4k/tick, a payback of about 600 ticks. That is still well inside the 7,793 ticks left. A total loss of the launch, like heavy-27, costs about $0.5–2.3M, or 2–10% of cash.

**Cash limits.** Cash is $23.9M. The plan allows spending half of what we hold above $10M, which is $6.9M, enough for two groups. The first group has now shown real income, so the $15M floor rule is met.

## Checklist
1. **Will the server sell us every ingredient?** Yes. The same modules and fuel were bought for group 1 at tick ~2164.
2. **Can it be built on Earth?** Yes. compute-32a, 32b and 32f were built and deployed.
3. **Is there an affordable departure window?** Probably. Group 1 left at tick 2206 with a backup at 2242, so windows seem to recur. My quick solver run (leo_return → eml4, ticks 2300–2800) found only 7.2 km/s, at the edge of its time-of-flight grid, so it is not reliable. **Ops should run the planning script they used for group 1** before buying anything.
4. **Has each step worked once?** Yes, since tick 2164: launch with `ken_ascent_heavy_v2`, refuelling at leo_return, the eml4 transfer, deployment, and all stations at 100% health.
5. **Does it pay back in time?** Yes, in about 330 ticks including transit, at today's price with our own price impact included.

## Still unknown (cheapest test first)
- **Output per Compute-High-1 station.** The ~18.5 units each is inferred, not read from telemetry. Test: read the compute-32a/32b telemetry, which is free. If the real figure is under 10 units, group 2's gain halves; drop group 3 and reconsider group 2.
- **Whether income holds.** The NEV slope covers only about 50 ticks, and world supply was still rising (104 → 109) during them. Test: re-measure at tick ~2400, as the plan's decision point already calls for, before group 3.
- **eml4 debris and wear.** None is seen yet. Group 2's repair station also gives a second fabricator in that orbit, which the plan requires anyway.
- **Rival supply.** Track world supply minus ours. If it grows by more than 20 units, recompute before group 3.

