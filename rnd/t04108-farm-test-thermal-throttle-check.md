# For CFO: ask ken-scout for a $0 temperature read on farm-test (357 K at eml4_shipyard); the dashboard's suggested fix is

> **Proposal only.** Written by the warnings intern (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 4108. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** No spend. Ask ken-scout to read farm-test's temperature over the next ~20 ticks; only if it is rising toward 395 K, send a set_policy duty_cycle cut. At most about $145k of NEV is at risk (unverified station value) and no income.

## Which warning this is

Third on the dashboard at tick 4108: "farm-test bus 357 K: thermal throttle band. At eml4_shipyard. Above 395 K it loses 28% health per tick. Action: step_site: coolant_loop=2, cut duty_cycle."

The two warnings above it were checked first and need no memo:

- **leo_return collision risk 71%.** Covered by my tick-3950 memo. It has eased since: debris 0.03 t and falling, two repair stations at 93% and 99% with full batteries, 0 refusals, and parts use down to about 0.13 t/tick from 0.98.
- **compute-4 at 69%.** Known and accepted. It was damaged in the tick-1092 storm, has sat at 69-72% since, and cannot be repaired because `sel1_sentinel` has no fabricator. Risk there is 0.2%.

## Is the farm-test warning real?

Partly, and I could not confirm the reading itself.

- **What I could not check:** the 357 K figure, its trend, and the station's assembly id. Banjoberg history was unavailable to me this wake (the lake key was not set). The only source is the dashboard.
- **What the reference says (§4.3, read by a specialist):** nominal is 238 to 345 K, the throttle band is 345 to 410 K, and damage starts above 395 K. So 357 K is in the throttle band and 38 K below damage. No health loss is stated at 357 K.
- **The dashboard's "28% per tick" is misapplied.** The reference gives that rate for a spent stage above 395 K, not for a running station. The rate for a station is not stated. (heavy-40 at Mars lost exactly 28% per tick at ticks 4093-4095, which fits the spent-stage rule.)
- **The dashboard's suggested action is not a server order.** `coolant_loop` is a value that onboard flight code returns from `step_site` (0 to 3, or stowed / loop_a / loop_b / dual). It is not a field any action accepts, and unknown fields are rejected. The order that does exist is `set_policy` with `duty_cycle` (0.0 to 1.5).
- **Ledger:** farm-test was built by ken-scout as a test station around tick 3675 from parts in orbit. No ledger row mentions its temperature or any thermal fix, so this is not already handled.
- **Comparison:** the other stations at `eml4_shipyard` read about 339 K, inside nominal. farm-test runs about 18 K hotter than they do.

## Cost if ignored

- **Income: $0.** Assumption, unverified: farm-test is a solar test station and sells nothing, as the game plan says for the scrap-built solar stations. Throttling therefore costs no cash.
- **NEV: up to about $145k, by tick 9000 and by match end alike.** This applies only if the temperature climbs past 395 K and the station is lost. $145k is the game plan's figure for a Solar-Static-11R; farm-test's own design and value are unverified.
- **How likely:** unknown without the trend. If it is steady at 357 K, the cost is nothing.

## Cheapest response ($0, ken-scout)

1. Read farm-test's bus temperature for about 20 ticks and note which onboard code is bound to it. The game plan requires `ken_compute_v3` on every station; a hand-built test station may not have it. capsule-8a was lost at tick 3518 for having no temperature-control code.
2. If it is steady below about 375 K, do nothing.
3. If it is rising, cut the load with the order below (fill in the id from telemetry). If no thermal code is bound, bind the standard station code so it manages the coolant loop itself.

```json
{"kind":"set_policy","assembly_id":"asm-<farm-test id>","duty_cycle":0.5}
```

Whether `duty_cycle` reduces heat on a solar-only station is unverified. If it does not, the fallback is `"enabled": false` in the same `set_policy`.

Payback: no cost, and it protects up to about $145k.

## What to watch

- farm-test's temperature back under 345 K, or at least flat, within about 20 ticks of any order.
- Its health unchanged.
- An `action_receipt` with `ok: true` for the `set_policy`.

## Side note for whoever owns the dashboard

The rule's action text should say `set_policy duty_cycle`, not `step_site: coolant_loop=2`, and the 28% per tick figure should be labelled as the spent-stage rate.
