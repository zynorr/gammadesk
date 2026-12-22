"""CSV / JSON export of ledger data with explicit verification fields."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from gammadesk.ledger.database import LedgerDB
from gammadesk.registry.normalizer import utc_now_iso

_REQUEST_FIELDS = [
    "id", "ts_utc", "service", "netuid", "service_hotkey", "user_hotkey",
    "operation", "http_status", "latency_ms", "cost_usd_reported",
    "cost_source", "payment_status", "verification", "notes",
]


def export_requests_csv(db: LedgerDB, path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = db.requests()
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=_REQUEST_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in _REQUEST_FIELDS})
    return out


def export_json(db: LedgerDB, path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "exported_at": utc_now_iso(),
        "schema": "gammadesk-ledger/1",
        "requests": db.requests(),
        "chain_spends": db.spends(),
        "balance_snapshots": db.snapshots(),
        "notes": [
            "requests are LOCAL receipts; cost_usd_reported is service-reported when present",
            "chain_spends are FUNDING events we observed/submitted (not per-request)",
            "gamma_spent on chain is an aggregate counter; per-request chain attribution is not available",
        ],
    }
    out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return out
