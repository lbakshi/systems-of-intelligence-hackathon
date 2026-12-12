# Close the vacuum-shipyard gap with one 9 t kit at leo_return (about $632k, 2.4% of cash)

> **Proposal only.** Written by the intern agent (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 2503. Woken by: first assignment. No orders were sent; a human decides.

**Recommendation:** Approve step 1 only for now: register the shipyard blueprint and build one packed kit on Earth (about $110k if accepted; cost of a refusal is not specified). If the server accepts it, fly it to leo_return on one dedicated heavy with 40 t of spare oxygen for the next eml4 group; all-in about $632k, worst case about $632k lost, no effect on income.

# Close the vacuum-shipyard gap with one kit at `leo_return`

Written at tick ~2525. No orders sent. This memo covers one gap; the other two are at the bottom.

## Which gap, and why this one

| Gap | Ours | Best | Decision this wake |
|---|---|---|---|
| `vacuum_shipyard_deployed` | false | true (Bluehats, since tick 520; only one rival has it) | **Propose below** |
| `booster_recovered_count` | 0 | 22 (Bluehats; 9 rivals ahead) | Next wake. Cheapest in cash ($2,000 per stand run) but needs new landing flight code, which a human cannot approve in a minute |
| `utility_revenue` | $0 | $20,895 (BnL Corp.) | Not proposable yet: the reference names the actions (`set_utility_tariff`, `publish_service_listing`) but gives no fields, payer or price rule |

I chose the shipyard because it is the only gap that uses order types we have already flown: a packed kit on a heavy to `leo_return`, then `deploy_kit` (as with `tug-12`, tick 1868). It is not the cheapest in cash; booster recovery is, if the code works.

## What it does for us

- **Score:** roughly neutral to slightly negative. We spend about $632k of cash. The $110k kit should return as infrastructure value and the 40 t of oxygen as inventory (both **unverified**). Net NEV cost is about $0.5M against a $25.6M lead.
- **Demo:** one flight milestone ("vacuum shipyard deployed") that only one rival has.
- **Side benefit:** 40 t of spare oxygen at `leo_return` for the next `eml4_shipyard` group. Three earlier burns failed or were re-sent for lack of fuel (ticks 1626, 1743, 2393).
- **Not claimed:** building stations in orbit. The reference lists `commission_shipyard_build` and `use_local_fabrication` without tying them to `shipyard_core`.

## The kit

From the reference section "Packed kits & Vacuum Shipyard Bootstrap" and the live catalog:

| Part | Mass | Cost | Power | Heat |
|---|---|---|---|---|
| `frame_orbital` | 3.0 t | $34,000 | draws 4 kW, stores 50 kWh | makes 3 kW, rejects 6 kW |
| `shipyard_core` | 4.2 t | $52,000 | draws 24 kW, stores 40 kWh | makes 22 kW, rejects 10 kW |
| `solar_array` | 0.85 t | $15,000 | makes 120 kW | |
| `radiator` | 1.0 t | $9,000 | | rejects 180 kW |
| **Total** | **9.05 t** | **$110,000** | 28 kW load against 120 kW | 25 kW made against 196 kW rejected |

Our probe on the same frame, array and radiator ran at 271–280 K with a 22 kW load (safe range 238–345 K). This kit makes more heat, so it should run warmer than that, not colder. **Unverified** until a stand run.

## Why `leo_return` and not `eml4_shipyard`

- `leo_return` needs one launch. `eml4_shipyard` needs a refuel and a transfer, which cost $2.3–2.5M per group.
- Debris at `leo_return` is 0.014 t now (catalog, this wake). It has spiked to 80 t before. Two things mitigate that: the orbit has a working fabricator, and the ledger showed 50–60 t of spare parts there at tick ~1626 (current stock not checked).
- **Assumption, unverified:** a `shipyard_core` on `frame_orbital` deployed at any orbital node sets the flag. The reference does not mention the flag at all. We do not know where Bluehats' shipyard is.

## Orders, in order

The reference gives only the fields shown here; it does not include `/v1/schema`. **Every other field name is unverified.** `ken-scout` should take the remaining fields from the payloads `scout.py build` and `scout.py fly` already send for packed kits.

1. **Test (free if `register_blueprint` is free; the reference does not say):**
   `register_blueprint` with `name: "Banjo-Yard-1"`, `frame: "frame_orbital"`, `modules: ["shipyard_core", "solar_array", "radiator"]`.
   Stop if refused.
2. **Build the kit, before buying any rocket (about $110k):**
   `build_assembly` with blueprint `Banjo-Yard-1`, `packed: true`, `label: "yard-kit-1"`.
   Stop if refused. Whether a refused build charges money is not specified; the missions doc says it does not.
3. **Site code ($750 per stand scenario):** the reference (§6.1) makes `step_site` mandatory for shipyard assemblies. Write a minimal one, modelled on `site_probe_v1.py`, and pass the stand scenarios including the storm.
4. **Rocket:** one Banjo-Heavy-A with `kits: ["yard-kit-1"]` and 40 t of `lox` as cargo. That is 49 t of payload, inside the 15–52 t range `ken_ascent_heavy_v2` passed on the stand.
5. **Launch** to `leo_return` with `ken_ascent_heavy_v2`. Only in clear weather, and only if debris there is under 5 t on the tick before.
6. **`deploy_kit`** with `kit_id: "yard-kit-1"`, `label: "yard-1"`.
7. **`bind_site_autonomy`** on `yard-1` with the step 3 code.
8. Unload the oxygen and scrap the rocket, as on earlier tanker flights.
9. **Check:** our leaderboard row shows `vacuum_shipyard_deployed: true`. Add `yard-1` to the repair watcher.

Each order counts as done only when its `action_receipt` says `ok: true`.

## Cost and worst case

| Item | Cost | Source |
|---|---|---|
| Kit | $110,000 | catalog `import_cost`, before build adjustments |
| Rocket | about $290,000 | group 2 receipts: $869k for three |
| Launch fuel | about $226,000 | moon-scout mission doc |
| 40 t oxygen | about $5,600 | Earth spot price $140.4 per t |
| Stand runs | about $3,000 | |
| **Total** | **about $632,000** | 2.4% of $26.6M cash; the 5% limit is $1.33M |

- **Worst case:** the launch fails or the deploy is refused, and we lose about $632k (2% of NEV). `heavy-27` was lost this way at tick 2013.
- **Second worst:** it deploys but the flag stays false. We keep the hardware value and the oxygen and learn that the flag needs something else.
- **Exposure before the rocket is bought:** $110k for the kit, plus about $3k of stand runs.
- **Income at risk:** none. This flight uses no fuel or rocket reserved for a compute group.

## Do not do

- Do not add the kit to a compute group's tanker or carrier. Group 2 had under 10 t of fuel margin, and the kit weighs 9 t.
- Do not use `frame_shipyard`. It is vacuum-only, so it cannot be built on Earth.

