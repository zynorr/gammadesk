"""Build data.js for the static read-only web console from real cached data."""

from __future__ import annotations

import json
from pathlib import Path

from gammadesk import config
from gammadesk.ledger.database import LedgerDB
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.normalizer import utc_now_iso

DISCLAIMERS = [
    "Cached service catalog data is NOT live chain state; see snapshot.scanned_at.",
    "Requests are LOCAL receipts; cost_usd_reported is service-reported when present.",
    "chain_spends are FUNDING events (not per-request). gamma_spent on chain is an aggregate counter.",
    "The browser console is read-only: it holds no keys and cannot sign or pay.",
]


def build_console_payload() -> dict:
    cache = RegistryCache()
    snap = cache.load_snapshot()
    services = cache.load_normalized()
    db = LedgerDB()
    try:
        payload = {
            "generated_at": utc_now_iso(),
            "network": config.selected_network(),
            "snapshot": (
                {
                    "block": snap.block,
                    "scanned_at": snap.scanned_at,
                    "subnet_count": snap.subnet_count,
                    "service_count": len(snap.services),
                    "tao_usd_price": snap.tao_usd_price,
                }
                if snap
                else None
            ),
            "services": [s.model_dump(mode="json") for s in services],
            "ledger": {
                "requests": db.requests(limit=200),
                "spends": db.spends(),
                "snapshots": db.snapshots()[-100:],
            },
            "disclaimers": DISCLAIMERS,
        }
    finally:
        db.close()
    return payload


def export_console_data(out_dir: str | Path) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = build_console_payload()
    js = "window.GAMMADESK_DATA = " + json.dumps(payload, indent=1) + ";\n"
    p = out / "data.js"
    p.write_text(js, encoding="utf-8")
    return p
