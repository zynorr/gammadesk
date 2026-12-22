"""Ledger record models.

Verification levels are explicit. A local request receipt is NOT an on-chain
per-request receipt: chain gamma_spent is an aggregate counter keyed by
(netuid, service hotkey, hotkey), so per-request chain attribution does not
exist. Funding events (mint/spend we submit) and consumption events (service
reported) are stored in separate tables.
"""

from __future__ import annotations

import uuid
from typing import Optional

from pydantic import BaseModel, Field


def _uuid() -> str:
    return str(uuid.uuid4())


class RequestRecord(BaseModel):
    id: str = Field(default_factory=_uuid)
    ts_utc: str
    service: str
    netuid: int
    service_hotkey: Optional[str] = None
    user_hotkey: Optional[str] = None
    operation: str
    http_status: Optional[int] = None
    latency_ms: Optional[int] = None
    cost_usd_reported: Optional[str] = None
    # header | body | balance_delta | none_readonly | none_error | none_unavailable
    cost_source: str = "none_readonly"
    # not_charged | charged_service_credit | unknown
    payment_status: str = "not_charged"
    # signed_hotkey_echo | http_observation | unreachable | simulation_never
    verification: str = "http_observation"
    notes: Optional[str] = None


class ChainSpend(BaseModel):
    """An on-chain gamma FUNDING event (mint/spend) we observed or submitted.

    Recorded only with a real transaction reference for submitted operations;
    spending aggregates read from chain go through notes/reconciliation.
    """

    ts_utc: str
    netuid: int
    user_hotkey: str
    service_hotkey: Optional[str] = None
    amount_gamma: str
    tx_block: Optional[int] = None
    extrinsic_id: Optional[str] = None
    note: Optional[str] = None


class BalanceSnapshotRow(BaseModel):
    ts_utc: str
    service: str
    netuid: int
    user_hotkey: Optional[str] = None
    credited_usd: Optional[str] = None
    used_usd: Optional[str] = None
    remaining_usd: Optional[str] = None
    raw_json: Optional[str] = None
