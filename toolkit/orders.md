# Orders, proposals and our prices

The ONLY way to spend game cash (caps and logging are enforced there):
```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/ceo/orders" -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"orders": [{"kind": "spot_trade", "node_id": "earth", "commodity": "lox", "delta_tonnes": 50}],
       "why": "expected NEV effect in numbers", "actor": "<your agent id>"}'
```
Allowed kinds: `spot_trade`, `post_market_order`, `cancel_market_order`, `submit_rfp_bid`, `propose_p2p_contract`,
`cancel_p2p_proposal`, `set_utility_tariff`, `set_earth_pad_tariff`, `publish_service_listing` (not survey_intel or
software_license: those belong to Banjoberg), `cancel_listing` (not Banjoberg's). Caps: about $200k estimated per
batch and $600k per 400 ticks. The reply says what was sent or why not; the real outcome is the `action_receipt`
(check `receipts` a few ticks later). Exact fields: `curl -s $SPACERACE_API_URL/v1/schema` (free).

Fleet actions are proposals for a human or `ken-scout`:
```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/ceo/propose" -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"proposal": "...", "why": "...", "est_cost_usd": 0}'
```
Our product prices (Terminal per query, Messenger flat):
```bash
curl -s -X POST "$LAKE_PUBLIC_URL/v1/prices" -H "X-API-Key: $LAKE_INTERNAL_KEY" \
  -d '{"terminal_query_usd": 40, "messenger_usd": 5000, "why": "...", "actor": "<id>"}'
```
Switch: `POST /v1/ceo {"live": false}` stops all orders (a human's call).
