# Utility-revenue gap: publish a relay tariff on the two probes we already own ($0 hardware); do not build anything for it

> **Proposal only.** Written by the intern agent (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 2833. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Send one set_utility_tariff order for probe-12 (llo_depot) at $25 per relayed command, and if the receipt is ok:true, the same for tug-12 (leo_return). No hardware; the only possible cost is an order fee the spec does not state. Expect at most a few hundred dollars: this gets us off zero if anyone routes through us, but it will not match BnL's $21.6k, and nothing more should be spent on this gap.

## Why this gap, this wake

The other two gaps (vacuum shipyard at tick 2503, booster recovery at tick 2669) already have memos and nothing has changed for them. Utility revenue is the only one left, and it can be attempted without buying anything.

## What the gap is worth

- The leader, BnL Corp., has **$21,609** of lifetime utility revenue. That is 0.06% of our $35.3M NEV.
- The market is almost dead. Since tick 2600, BnL gained $714, deepkang gained $3,475, Bluehats gained $0 (Banjoberg leaderboard, tick 2829).
- **Score effect: about zero.** Demo effect: one line, "we run a public utility", once the number is above zero.
- **Not worth any hardware.** A depot, power beamer or shipyard built to chase $21k would cost hundreds of thousands of dollars.

## The free attempt

The reference lets `set_utility_tariff` apply to a `comms_relay` assembly. Both moon-scout probes carry a `comms_relay` module (mission file: `frame_orbital` with `sensor_suite`, `comms_relay`, `solar_array`, `radiator`):

| Probe | Node | Public relays already there | Their price |
|---|---|---|---|
| probe-12 | `llo_depot` | Bluehats `llo_shipyard_1` | $40 per command |
| tug-12 | `leo_return` | Bluehats, two relays | $40 per command |

I priced ours at $25 to undercut the $40.

## Orders, in sequence

Replace the ids with the server's assembly ids from telemetry. `probe-12` and `tug-12` are our labels; I could not read the `asm-…` ids.

1. Test, on probe-12 first because it is idle and in a clean orbit:
```json
{"kind": "set_utility_tariff", "assembly_id": "<asm-id of probe-12>", "tariff": {"public_access": true, "relay_price_per_cmd": 25.0}}
```
2. Only if the receipt says `ok: true` and cash did not drop:
```json
{"kind": "set_utility_tariff", "assembly_id": "<asm-id of tug-12>", "tariff": {"public_access": true, "relay_price_per_cmd": 25.0}}
```
3. Check after about 200 ticks: both should appear in the public utilities feed, and `utility_revenue` on our leaderboard row should be above zero. If it is still zero at tick ~3400, leave it and close the gap as "not worth more".

Leave the depot, power and shipyard prices out of the tariff. We do not want rivals drawing our fuel or power.

## Cost and worst case

- **Cost:** $0 for hardware. The order fee for `set_utility_tariff` is not specified in the reference, which is why step 1 is a single order with a cash check.
- **Worst case:** the server refuses the order (nothing lost), or rival traffic uses probe bandwidth (125 units). Neither probe has a job now. To undo it, send the same order with `"public_access": false`.
- **Keep the tug-12 order clear of the probe launch holds** at `leo_return` (ticks 3390–3530 and 3895–4035). The simplest way is to send both before tick 3345.

## Unverified assumptions

- **A probe counts as a `comms_relay` assembly.** The spec lists the kind but not whether one relay module on a frame qualifies. Step 1 tests this.
- **How customers get charged for relay use is not specified.** The reference mentions only "automatic solar-conjunction/farside relay peering" under `set_peering_policy`. If routing does not pick the cheapest relay, or needs a peering policy on our side, revenue may stay at zero. Bluehats' relay revenue has been flat since tick 2600, which suggests relay traffic is thin.
- **tug-12 still exists.** It was last confirmed in the ledger at tick 1930, and `leo_return` debris has been high since.
- **`utility_revenue` is not described in the v18.3.0 reference at all.** I take it from the leaderboard feed only.
- **Omitted tariff fields default to "not offered".** Rival listings in the feed show them as `null`, which is consistent, but I have not seen it stated.

## What I did not propose

Selling our spare oxygen at `leo_return` through `depot_price_per_t` is the one route with real customers (`buy_depot_fuel`). It needs a depot assembly we do not have, and that fuel is reserved for the eml4 groups and the probes.
