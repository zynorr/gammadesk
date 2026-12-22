"""Targon (SN4): read-only balance + service metadata.

NOTE: the old api.targon.com /v1 endpoints returned HTTP 410 in the Phase 2
audit; GammaDesk uses the manifest-declared balance endpoint only.
"""

from __future__ import annotations

from gammadesk.services.base import BaseServiceAdapter

API_BASE = "https://api.targon.com"


class TargonAdapter(BaseServiceAdapter):
    name = "targon"
    balance_uses_hotkey_query = True
    fallback_balance_url = f"{API_BASE}/tha/v3/me/balance"
