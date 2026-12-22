"""Reconciliation between service-reported usage and balance snapshots.

LIMITATION (by chain design): gamma_spent is an aggregate counter keyed by
(netuid, service hotkey, hotkey). Per-request on-chain attribution does not
exist. Reconciliation therefore compares LOCAL request receipts and
SERVICE-REPORTED costs against SERVICE-REPORTED balance deltas, and treats
on-chain funding events as a separate layer.
"""

from __future__ import annotations

from decimal import Decimal

from gammadesk.ledger.database import LedgerDB

_TOL = Decimal("0.000001")

NOTE = (
    "Chiain gamma_spent is an aggregate counter (netuid, service hotkey, hotkey). "
    "Per-request on-chain attribution is NOT available; receipts are local + "
    "service-reported only."
).replace("Chiain", "Chain")


def _dec(s) -> Decimal | None:
    if s is None or s == "":
        return None
    try:
        return Decimal(str(s))
    except Exception:
        return None


def reconcile(db: LedgerDB) -> dict:
    requests = db.requests()
    snapshots = db.snapshots()

    by_service: dict[str, dict] = {}
    for r in requests:
        s = by_service.setdefault(
            r["service"],
            {"requests": 0, "reported_cost_usd": Decimal("0"), "cost_entries": 0},
        )
        s["requests"] += 1
        c = _dec(r.get("cost_usd_reported"))
        if c is not None:
            s["reported_cost_usd"] += c
            s["cost_entries"] += 1

    warnings: list[dict] = []
    for service, agg in by_service.items():
        snaps = [x for x in snapshots if x["service"] == service]
        if len(snaps) >= 2:
            first, last = snaps[0], snaps[-1]
            u0, u1 = _dec(first.get("used_usd")), _dec(last.get("used_usd"))
            if u0 is not None and u1 is not None:
                delta = u1 - u0
                implied = agg["reported_cost_usd"]
                if abs(delta - implied) > _TOL and (delta != 0 or implied != 0):
                    warnings.append(
                        {
                            "service": service,
                            "issue": "balance_delta_vs_reported_cost_mismatch",
                            "detail": f"snapshot used_usd delta={delta} vs reported costs={implied}",
                        }
                    )
        elif agg["cost_entries"] > 0:
            warnings.append(
                {
                    "service": service,
                    "issue": "insufficient_snapshots",
                    "detail": "costs reported but fewer than 2 balance snapshots to reconcile against",
                }
            )

    out_services = {}
    for service, agg in by_service.items():
        out_services[service] = {
            "requests": agg["requests"],
            "reported_cost_usd": str(agg["reported_cost_usd"]),
            "cost_entries": agg["cost_entries"],
        }

    return {
        "generated_by": "gammadesk ledger --reconcile",
        "services": out_services,
        "warnings": warnings,
        "notes": [NOTE],
        "chain_funding_events": len(db.spends()),
    }
