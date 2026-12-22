"""SQLite storage for the usage ledger (stdlib sqlite3, Decimal-safe TEXT)."""

from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path

from gammadesk import config
from gammadesk.ledger.models import BalanceSnapshotRow, ChainSpend, RequestRecord

_SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
  id TEXT PRIMARY KEY,
  ts_utc TEXT NOT NULL,
  service TEXT NOT NULL,
  netuid INTEGER NOT NULL,
  service_hotkey TEXT,
  user_hotkey TEXT,
  operation TEXT NOT NULL,
  http_status INTEGER,
  latency_ms INTEGER,
  cost_usd_reported TEXT,
  cost_source TEXT NOT NULL,
  payment_status TEXT NOT NULL,
  verification TEXT NOT NULL,
  notes TEXT
);
CREATE TABLE IF NOT EXISTS chain_spends (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts_utc TEXT NOT NULL,
  netuid INTEGER NOT NULL,
  user_hotkey TEXT NOT NULL,
  service_hotkey TEXT,
  amount_gamma TEXT NOT NULL,
  tx_block INTEGER,
  extrinsic_id TEXT,
  note TEXT
);
CREATE TABLE IF NOT EXISTS balance_snapshots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts_utc TEXT NOT NULL,
  service TEXT NOT NULL,
  netuid INTEGER NOT NULL,
  user_hotkey TEXT,
  credited_usd TEXT,
  used_usd TEXT,
  remaining_usd TEXT,
  raw_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_requests_service ON requests(service);
CREATE INDEX IF NOT EXISTS idx_requests_ts ON requests(ts_utc);
"""

_REQUEST_COLS = (
    "id, ts_utc, service, netuid, service_hotkey, user_hotkey, operation, "
    "http_status, latency_ms, cost_usd_reported, cost_source, payment_status, "
    "verification, notes"
)

_SELECT_REQUESTS_SQL = (
    "SELECT id, ts_utc, service, netuid, service_hotkey, user_hotkey, operation, "
    "http_status, latency_ms, cost_usd_reported, cost_source, payment_status, "
    "verification, notes FROM requests"
)


class LedgerDB:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path else config.ledger_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(_SCHEMA)
        self.conn.commit()

    # --- inserts (idempotent) ------------------------------------------------
    def insert_request(self, rec: RequestRecord) -> bool:
        cur = self.conn.execute(
            f"INSERT OR IGNORE INTO requests ({_REQUEST_COLS}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                rec.id, rec.ts_utc, rec.service, rec.netuid, rec.service_hotkey,
                rec.user_hotkey, rec.operation, rec.http_status, rec.latency_ms,
                rec.cost_usd_reported, rec.cost_source, rec.payment_status,
                rec.verification, rec.notes,
            ),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def insert_spend(self, rec: ChainSpend) -> int:
        cur = self.conn.execute(
            "INSERT INTO chain_spends (ts_utc, netuid, user_hotkey, service_hotkey, "
            "amount_gamma, tx_block, extrinsic_id, note) VALUES (?,?,?,?,?,?,?,?)",
            (
                rec.ts_utc, rec.netuid, rec.user_hotkey, rec.service_hotkey,
                rec.amount_gamma, rec.tx_block, rec.extrinsic_id, rec.note,
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid or 0)

    def insert_snapshot(self, row: BalanceSnapshotRow) -> int:
        cur = self.conn.execute(
            "INSERT INTO balance_snapshots (ts_utc, service, netuid, user_hotkey, "
            "credited_usd, used_usd, remaining_usd, raw_json) VALUES (?,?,?,?,?,?,?,?)",
            (
                row.ts_utc, row.service, row.netuid, row.user_hotkey,
                row.credited_usd, row.used_usd, row.remaining_usd, row.raw_json,
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid or 0)

    # --- queries ------------------------------------------------------------------
    def requests(self, service: str | None = None, limit: int | None = None) -> list[dict]:
        # Only static fragments are concatenated; all values are bound as SQL parameters.
        q = _SELECT_REQUESTS_SQL
        params: list = []
        if service:
            q += " WHERE service = ?"
            params.append(service)
        q += " ORDER BY ts_utc DESC, rowid DESC"
        if limit:
            q += " LIMIT ?"
            params.append(int(limit))
        return [dict(r) for r in self.conn.execute(q, params).fetchall()]

    def spends(self) -> list[dict]:
        rows = self.conn.execute("SELECT * FROM chain_spends ORDER BY id ASC").fetchall()
        return [dict(r) for r in rows]

    def snapshots(self, service: str | None = None) -> list[dict]:
        q = "SELECT * FROM balance_snapshots"
        params: list = []
        if service:
            q += " WHERE service = ?"
            params.append(service)
        q += " ORDER BY id ASC"
        return [dict(r) for r in self.conn.execute(q, params).fetchall()]

    def summary_by_service(self) -> dict:
        rows = self.conn.execute(
            "SELECT service, COUNT(*) AS n, "
            "SUM(CASE WHEN http_status BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS ok "
            "FROM requests GROUP BY service"
        ).fetchall()
        return {r["service"]: {"requests": r["n"], "successful": r["ok"]} for r in rows}

    def close(self) -> None:
        with contextlib.suppress(Exception):
            self.conn.close()
