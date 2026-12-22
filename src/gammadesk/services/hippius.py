"""Hippius (SN75): read-only account/balance capability. No storage writes in MVP."""

from __future__ import annotations

from gammadesk.services.base import BaseServiceAdapter

API_BASE = "https://api.hippius.com"


class HippiusAdapter(BaseServiceAdapter):
    name = "hippius"
    balance_uses_hotkey_query = True
    fallback_balance_url = f"{API_BASE}/api/billing/gamma/balance"
