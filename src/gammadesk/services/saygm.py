"""SayGM (SN28): balance uses a signed query string; public model catalog."""

from __future__ import annotations

from gammadesk.services.base import BaseServiceAdapter, openai_model_rows

API_BASE = "https://api.saygm.com"


class SayGMAdapter(BaseServiceAdapter):
    name = "saygm"
    balance_uses_hotkey_query = True  # GET /balance?hotkey=<ss58>, signed incl. query
    fallback_balance_url = f"{API_BASE}/balance"

    def models(self) -> list[dict]:
        status, data, _ = self._public_get(f"{API_BASE}/v1/models", operation="models")
        if status == 200:
            return [
                {"id": m.get("id"), "owned_by": m.get("owned_by")}
                for m in openai_model_rows(data)
            ]
        return []
