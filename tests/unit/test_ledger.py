"""Ledger tests: idempotency, summaries, snapshots, reconciliation, exports."""

from __future__ import annotations

import json

from gammadesk.ledger.database import LedgerDB
from gammadesk.ledger.export import export_json, export_requests_csv
from gammadesk.ledger.models import RequestRecord
from gammadesk.ledger.reconciliation import reconcile
from gammadesk.ledger.recorder import LedgerRecorder


def test_idempotent_inserts(tmp_path):
    db = LedgerDB(tmp_path / "l.db")
    rec = RequestRecord(
        id="fixed-id", ts_utc="2026-01-01T00:00:00Z", service="desearch", netuid=22,
        operation="balance", http_status=200,
    )
    assert db.insert_request(rec) is True
    assert db.insert_request(rec) is False  # INSERT OR IGNORE
    assert len(db.requests()) == 1
    db.close()


def test_recorder_summary_and_snapshot(tmp_path):
    db = LedgerDB(tmp_path / "l.db")
    r = LedgerRecorder(db)
    r.record_http_call(service="desearch", netuid=22, operation="balance", http_status=200, latency_ms=100)
    r.record_http_call(service="desearch", netuid=22, operation="web", http_status=402, latency_ms=50, notes="insufficient_balance")
    summary = db.summary_by_service()["desearch"]
    assert summary["requests"] == 2 and summary["successful"] == 1
    r.record_balance_snapshot(
        service="desearch", netuid=22, user_hotkey="hot", credited_usd="0.00",
        used_usd="0.00", remaining_usd="0.00", raw={"hotkey": "hot"},
    )
    assert len(db.snapshots(service="desearch")) == 1
    db.close()


def test_reconcile_flags_snapshot_mismatch(tmp_path):
    db = LedgerDB(tmp_path / "l.db")
    r = LedgerRecorder(db)
    r.record_balance_snapshot(service="desearch", netuid=22, user_hotkey="h", credited_usd="1.0", used_usd="0.0", remaining_usd="1.0", raw={})
    r.record_http_call(
        service="desearch", netuid=22, operation="web", http_status=200, latency_ms=10,
        cost_usd_reported="0.25", cost_source="header", payment_status="charged_service_credit",
    )
    r.record_balance_snapshot(service="desearch", netuid=22, user_hotkey="h", credited_usd="1.0", used_usd="0.5", remaining_usd="0.5", raw={})
    report = reconcile(db)
    assert any(w["issue"] == "balance_delta_vs_reported_cost_mismatch" for w in report["warnings"])
    assert any("aggregate counter" in n for n in report["notes"])
    db.close()


def test_reconcile_clean_when_delta_matches(tmp_path):
    db = LedgerDB(tmp_path / "l.db")
    r = LedgerRecorder(db)
    r.record_balance_snapshot(service="desearch", netuid=22, user_hotkey="h", credited_usd="1.0", used_usd="0.0", remaining_usd="1.0", raw={})
    r.record_http_call(
        service="desearch", netuid=22, operation="web", http_status=200, latency_ms=10,
        cost_usd_reported="0.25", cost_source="header", payment_status="charged_service_credit",
    )
    r.record_balance_snapshot(service="desearch", netuid=22, user_hotkey="h", credited_usd="1.0", used_usd="0.25", remaining_usd="0.75", raw={})
    report = reconcile(db)
    assert report["warnings"] == []
    db.close()


def test_exports(tmp_path):
    db = LedgerDB(tmp_path / "l.db")
    LedgerRecorder(db).record_http_call(service="desearch", netuid=22, operation="balance", http_status=200, latency_ms=10)
    csv_path = export_requests_csv(db, tmp_path / "out.csv")
    json_path = export_json(db, tmp_path / "out.json")
    assert "desearch" in csv_path.read_text(encoding="utf-8")
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["schema"] == "gammadesk-ledger/1"
    assert payload["requests"][0]["service"] == "desearch"
    assert any("not per-request" in n for n in payload["notes"])
    db.close()
