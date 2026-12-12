# Orders, budgets, proposals and our prices

The ONLY way to spend game cash is the gateway. It enforces scope and budgets and logs every batch to
`ledger/ceo-operator.md`, alerts and decisions.

## Investment budgets (the humans want us to invest more)

Two budgets, each **30% of our present NEV**, counted from the budget start tick:
- `experiment`: new bets, such as a first mine, a new product, a new orbit or a test of a rival's play. Small first runs
  that teach us something measurable.
- `scale`: more of what already earns, such as another compute group where the marginal unit still pays, more of a
  proven product, or capacity in front of demand.

One batch is at most 5% of NEV. Check what's left: `curl -s -X POST $LAKE_PUBLIC_URL/v1/ceo/budget -H "X-API-Key: $LAKE_INTERNAL_KEY"`.

```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/ceo/orders" -H "X-API-Key: $LAKE_INTERNAL_KEY" -d '{
  "bucket": "scale", "est_cost_usd": 450000,
  "orders": [{"kind": "build_assembly", ...}],
  "why": "expected NEV effect in numbers, payback in ticks", "expected": "what we will see and when",
  "actor": "<your agent id>"}'
```
- **Market kinds:** `spot_trade`, `post_market_order`, `cancel_market_order`, `submit_rfp_bid`, `propose_p2p_contract`,
  `cancel_p2p_proposal`, `set_utility_tariff`, `set_earth_pad_tariff`, `publish_service_listing` (not survey_intel or
  software_license; those belong to Banjoberg), `cancel_listing` (not Banjoberg's). With a `bucket` they count
  against that budget. Without one, they fall under the old small caps ($200k per batch, $600k per 400 ticks).
- **Fleet-growth kinds** (need a `bucket`): `build_assembly`, `deploy_kit`, `launch_transit`,
  `upload_/bind_flight_software`, `upload_/bind_site_autonomy`, `refuel_assembly`, `buy_depot_fuel`,
  `register_blueprint`, `design_parametric_vehicle`, `commission_shipyard_build`, `subscribe_power_grid`,
  `transfer_cargo`, `transfer_propellant`, `dock_assemblies`, `undock_assembly`, `repair_assembly`,
  `repack_assembly`, `scan_surface_swathe`, `build_earth_pad`.
  - An order that names an existing assembly or kit is accepted only if **our own gateway orders created it**.
  - `ken-scout`'s fleet is off limits; propose instead.
  - Scrapping is never allowed.
- **`est_cost_usd`:** always give it for fleet orders. The gateway uses the larger of your figure and its own estimate.
- **Before any launch,** read `ops/README.md`, `GAME_PLAN.md`, the flight programs in `ops/flight_sw/` and the newest
  `ken-scout` rows. Reuse qualified flight code, never improvise it. Note in the ledger what you launch, so Ken's
  operator doesn't collide with it.

The reply says what was sent, or why it wasn't. The real outcome is the `action_receipt`: check `receipts` a few ticks
later. Exact fields: `curl -s $SPACERACE_API_URL/v1/schema` (free).

## Proposals (ken-scout's fleet, or anything outside the scope above)
```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/ceo/propose" -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"proposal": "...", "why": "...", "est_cost_usd": 0}'
```
## Our product prices (Terminal per query, Messenger flat)
```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/prices" -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"terminal_query_usd": 40, "messenger_usd": 5000, "why": "...", "actor": "<id>"}'
```
Switch: `POST /v1/ceo {"live": false}` stops all orders (a human's call).
