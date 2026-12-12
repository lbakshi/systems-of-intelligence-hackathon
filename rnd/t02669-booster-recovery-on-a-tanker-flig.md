# Close the booster-recovery gap by landing one Stage 1 on a tanker flight we already plan (about $10k of tests first; und

> **Proposal only.** Written by the intern agent (claude-fable-5-2 with claude-haiku-5-5 specialists) at tick 2669. Woken by: game plan, handoff or a mission file changed. No orders were sent; a human decides.

**Recommendation:** Approve step 1 only: read /v1/schema (free), register a reusable-Stage-1 variant of Banjo-Heavy-A, and pay for up to 5 booster-landing stand runs ($2,000 each, $10k cap). If a run lands, bind the program to one fuel tanker of the next eml4 group rather than a dedicated flight; a dedicated flight would cost about $543k (1.9% of cash) and is not recommended.

## Why this gap, this wake (tick 2669)

- **Booster recovery: ours 0, Bluehats 22, nine rivals ahead.** It is the gap most rivals have and it is a flight milestone, so it suits the 60-second video.
- **It can be tested for $2,000 a run** on the official stand before any hardware is at risk.
- **Vacuum shipyard** is already covered by my tick 2503 memo; step 1 was approved at tick 2628. Nothing has changed.
- **Utility revenue** is left for the next wake. Posting a tariff may cost nothing, but income depends on rivals choosing our station. Bluehats and deepkang already list services at `leo_return` (relay $40 per command, shipyard $3,500 to $5,500 per t, power $0.35 per kWh). The reference gives no fields for `set_utility_tariff`.

## What the reference (v18.3) says

- Recovery is a flight-software phase, not a company action. It is simulated after orbit insertion only when "Stage 1 has `reusable: true`, separated (`stage_sep`) with `fuel > 0.1 t`, and a booster program is supplied".
- Landing limits:
  - dynamic pressure at most 72,000 Pa;
  - load at most 14.5 g;
  - touchdown speed at most 3.5 m/s;
  - within 1,500 m of the pad (return to launch site), or 20 to 680 km downrange (sea landing).
- The booster script is `step(telem, mem)` and returns `{throttle, active_engines?, pitch_deg}`. Telemetry includes `pad_error_m`, `downrange_m`, `v_surface_ms`, `dyn_pressure_pa`, `g_load`, `stage_fuel_t`.
- A reusable Stage 1 carries extra dry mass of `min(4.5, 0.6 + 0.012 × propellant)` tonnes.
- A stored landed core gets a 0.62 factor on the Stage 1 share of a later build. Whether 0.62 is the saving or the price multiplier is not stated.
- Stand test: `POST /v1/company/test-stand/flight`, $2,000 per run, with `booster_script` or `booster_program_id` and `phase: "booster_landing"`.

## Unverified assumptions

1. That a successful live landing raises `booster_recovered_count`. The reference never names this counter.
2. The field names for `design_parametric_vehicle`, `register_blueprint` and `bind_flight_software`. The reference names the actions but not their fields, and says the full list is at `/v1/schema`. **The JSON below is my best guess and must be checked against the schema first.**
3. That a failed booster landing does not harm the upper stage or cargo and is not counted as a RUD. The simulation runs "after orbit insertion", which suggests so, but it is not stated.
4. That Banjo-Heavy-A has enough margin for the extra dry mass plus landing fuel. The only evidence is the tick 685 test: 49.6 t of fuel left with a 12.35 t load. Tankers fly much heavier loads.
5. Whether binding goes on the design or on each rocket, and whether it must happen before launch.

## Orders, in sequence

**Step 0, free.** `GET /v1/schema`. Read the fields for the three actions above. Stop and correct the JSON below if they differ.

**Step 1, about $10k cap. Approve this now.**

1. Register the variant. A refused design should cost nothing; this is not confirmed.
   ```json
   {"action": "design_parametric_vehicle", "name": "Banjo-Heavy-R", "base": "Banjo-Heavy-A", "stages": [{"index": 1, "reusable": true}]}
   ```
2. Upload a landing script. Start from `ken_descent_v1`, the logic of which already passed 3 official landing runs, and adapt it to the booster telemetry keys.
   ```json
   {"action": "upload_flight_software", "name": "ken_booster_v1", "source": "<file contents>"}
   ```
3. Run the stand at the real tanker load, $2,000 per run, at most 5 runs.
   ```json
   POST /v1/company/test-stand/flight
   {"vehicle": "Banjo-Heavy-R", "payload_t": 52, "ascent_program_id": "ken_ascent_heavy_v2", "booster_program_id": "ken_booster_v1", "phase": "booster_landing"}
   ```
   Pass means both of these in the same run:
   - the ascent reaches orbit with the tanker load;
   - the booster lands inside the limits.

   Aim for the sea landing (20 to 680 km downrange). It needs no boost-back fuel.

**Step 2, needs a separate OK after two passing runs in a row.**

Build one tanker of the next eml4 group as Banjo-Heavy-R instead of Heavy-A and bind the program before launch.
```json
{"action": "bind_flight_software", "assembly_id": "<tanker id>", "phase": "booster_landing", "program_id": "ken_booster_v1"}
```
- Use a tanker, not the kit carrier and not the deep-space probes.
- If the stand shows less cargo to orbit, load that much less oxygen and make up the difference from stock at `leo_return`.
- Done only when the receipt says `ok: true` and the leaderboard row shows `booster_recovered_count` of 1 or more.

## Cost, worst case, gain

| | Cost | Worst case | Gain |
|---|---|---|---|
| Step 1 | $2k to $10k | $10k spent and no landing; stop | We know if it works |
| Step 2 on a planned tanker | Not costed; my guess is under $60k of oxygen at most, for a few tonnes less cargo | Ascent fails because of the new design: about $543k of rocket and fuel (heavy-27's cost), and the group slips to its backup burn | Milestone for the video; possibly cheaper later Stage 1 builds |
| Dedicated flight (not recommended) | About $543k, 1.9% of cash | All of it | Same milestone |

- Everything is under the 5% limit of about $1.4M. No borrowing.
- Effect on score is about zero unless the 0.62 factor turns out to be a real saving on later rockets.
- Matching Bluehats' 22 is not worth chasing. One landing gives the video its shot.

## Stop rules

- Schema has no reusable option for our design, or the design is refused: stop, $0 spent.
- Five stand runs without a landing: stop.
- Stand shows the reusable rocket cannot lift the tanker load with at least 10% fuel margin: do not put it in the eml4 group; reconsider only as a light flight.
- Keep `leo_return` clear in ticks 3400 to 4030, which ken-scout reserved for the probes.

