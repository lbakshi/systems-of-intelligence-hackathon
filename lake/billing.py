"""Prepaid query credits, settled over the game's own rails.

How a rival pays (no out-of-band trust needed):

1. KEY.   They pick a secret, DM us (`send_comms`, recipient = us, topic
          `banjo-data-key`) with body = sha256 hex of the secret. We see the DM on our
          company stream and bind that hash to the *sender's* company id. The secret
          itself never crosses the game server. First key -> free trial credits.
2. PAY.   They `propose_p2p_contract` to us with any payment. Once the contract is
          accepted/settled, payment // price_per_query credits land on their account.
3. QUERY. `POST /v1/query` with `X-API-Key: <secret>`; one credit per successful query.

Admin: `python -m lake.billing grant co-123 100 "discord deal"` / `balances` / `key co-123`.
"""
from __future__ import annotations

import hashlib
import json
import re
import secrets
import sys

from . import settings
from .store import Store

PAID_STATUSES = {"active", "accepted", "completed", "fulfilled", "settled"}
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")


def hash_key(secret: str) -> str:
    return hashlib.sha256(secret.strip().encode()).hexdigest()


def credit(priv: Store, company_id: str, delta: int, reason: str, ref: str | None) -> bool:
    """Idempotent on (reason, ref). Returns True if a new ledger row was written."""
    if ref is not None and priv.one("SELECT 1 FROM ledger WHERE reason=? AND ref=?", [reason, ref]):
        return False
    priv.write("INSERT INTO ledger(company_id, delta, reason, ref) VALUES (?,?,?,?)",
               [company_id, int(delta), reason, ref])
    return True


def balance(priv: Store, company_id: str) -> int:
    return int(priv.one("SELECT COALESCE(SUM(delta), 0) FROM ledger WHERE company_id=?", [company_id]) or 0)


def register_key(priv: Store, company_id: str, key_hash: str, source: str) -> None:
    priv.write("INSERT OR REPLACE INTO api_keys(key_hash, company_id, source) VALUES (?,?,?)",
               [key_hash, company_id, source])
    credit(priv, company_id, settings.FREE_TRIAL_QUERIES, "free_trial", company_id)


def company_for(priv: Store, secret: str) -> str | None:
    return priv.one("SELECT company_id FROM api_keys WHERE key_hash=?", [hash_key(secret)])


def on_dm(priv: Store, dm: dict) -> None:
    if (dm.get("topic") or "").strip().lower() != settings.KEY_TOPIC or not dm.get("sender_id"):
        return
    m = HEX64.search((dm.get("body") or "").lower())
    if m:
        register_key(priv, dm["sender_id"], m.group(0), f"dm:{dm.get('id')}")


def on_contracts(priv: Store, contracts: list[dict], tick: int) -> None:
    for c in contracts:
        cid = c.get("id") or c.get("contract_id")
        if not cid:
            continue
        status = str(c.get("status") or c.get("state") or "").lower()
        proposer = c.get("proposer_id") or c.get("buyer_id") or c.get("from_company_id")
        payment = float(c.get("payment") or c.get("payment_usd") or 0)
        priv.write(
            "INSERT INTO contracts_seen VALUES (?,?,?,?,?,?,?) ON CONFLICT (contract_id) DO UPDATE SET "
            "status=excluded.status, last_tick=excluded.last_tick, payload=excluded.payload",
            [cid, status, proposer, payment, tick, tick, json.dumps(c)])
        if proposer and proposer != settings.OUR_COMPANY_ID and status in PAID_STATUSES:
            credit(priv, proposer, int(payment // settings.PRICE_PER_QUERY_USD), "contract", cid)


def main(argv: list[str]) -> None:
    from .store import open_private
    priv = open_private(settings.PRIVATE_DB)
    cmd = argv[0] if argv else "balances"
    if cmd == "grant":
        credit(priv, argv[1], int(argv[2]), "admin_grant", None)
        print(argv[1], "balance:", balance(priv, argv[1]))
    elif cmd == "key":   # mint a key for a company we sold to out of band; prints the secret ONCE
        secret = "bdl_" + secrets.token_urlsafe(24)
        register_key(priv, argv[1], hash_key(secret), "admin")
        print(secret)
    else:
        for r in priv.cursor().execute(
                "SELECT company_id, SUM(delta) credits, SUM(CASE WHEN reason='query' THEN -delta ELSE 0 END) used "
                "FROM ledger GROUP BY 1 ORDER BY 3 DESC").fetchall():
            print(*r)
        print("pending contracts:", priv.cursor().execute(
            "SELECT contract_id, status, proposer_id, payment FROM contracts_seen").fetchall())


if __name__ == "__main__":
    main(sys.argv[1:])
