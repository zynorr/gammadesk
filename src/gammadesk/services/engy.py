"""Engy (SN53): balance via query lookup; OpenAI-compatible public model list."""

from __future__ import annotations

from gammadesk.services.base import BaseServiceAdapter

API_BASE = "https://api.engy.ai"


class EngyAdapter(BaseServiceAdapter):
    name = "engy"
    balance_uses_hotkey_query = True
    fallback_balance_url = f"{API_BASE}/gamma/balance"

    def models(self) -> list[dict]:
        status, data, _ = self._public_get(f"{API_BASE}/v1/models", operation="models")
        if status == 200 and isinstance(data, dict):
            rows = data.get("data") if isinstance(data.get("data"), list) else []
            return [{"id": m.get("id"), "owned_by": m.get("owned_by")} for m in rows if isinstance(m, dict)]
        return []
