"""High-level ledger recording API used by service adapters and the CLI."""

from __future__ import annotations

import json

from gammadesk.ledger.database import LedgerDB
from gammadesk.ledger.models import BalanceSnapshotRow, ChainSpend, RequestRecord
from gammadesk.registry.normalizer import utc_now_iso


class LedgerRecorder:
    def __init__(self, db: LedgerDB | None = None) -> None:
        self.db = db or LedgerDB()

    def record_request(self, **kw) -> tuple[RequestRecord, bool]:
        rec = RequestRecord(**kw)
        inserted = self.db.insert_request(rec)
        return rec, inserted

    def record_http_call(
        self,
        *,
        service: str,
        netuid: int,
        operation: str,
        http_status: int | None,
        latency_ms: int | None,
        service_hotkey: str | None = None,
        user_hotkey: str | None = None,
        cost_usd_reported: str | None = None,
        cost_source: str = "none_readonly",
        payment_status: str = "not_charged",
        verification: str = "http_observation",
        notes: str | None = None,
    ) -> RequestRecord:
        rec, _ = self.record_request(
            ts_utc=utc_now_iso(),
            service=service,
            netuid=netuid,
            service_hotkey=service_hotkey,
            user_hotkey=user_hotkey,
            operation=operation,
            http_status=http_status,
            latency_ms=latency_ms,
            cost_usd_reported=cost_usd_reported,
            cost_source=cost_source,
            payment_status=payment_status,
            verification=verification,
            notes=notes,
        )
        return rec

    def record_balance_snapshot(
        self,
        *,
        service: str,
        netuid: int,
        user_hotkey: str | None,
        credited_usd: str | None,
        used_usd: str | None,
        remaining_usd: str | None,
        raw: dict | None = None,
    ) -> int:
        row = BalanceSnapshotRow(
            ts_utc=utc_now_iso(),
            service=service,
            netuid=netuid,
            user_hotkey=user_hotkey,
            credited_usd=credited_usd,
            used_usd=used_usd,
            remaining_usd=remaining_usd,
            raw_json=json.dumps(raw or {}, sort_keys=True)[:4000],
        )
        return self.db.insert_snapshot(row)

    def record_spend(
        self,
        *,
        netuid: int,
        user_hotkey: str,
        service_hotkey: str | None,
        amount_gamma: str,
        tx_block: int | None = None,
        extrinsic_id: str | None = None,
        note: str | None = None,
    ) -> int:
        return self.db.insert_spend(
            ChainSpend(
                ts_utc=utc_now_iso(),
                netuid=netuid,
                user_hotkey=user_hotkey,
                service_hotkey=service_hotkey,
                amount_gamma=amount_gamma,
                tx_block=tx_block,
                extrinsic_id=extrinsic_id,
                note=note,
            )
        )
