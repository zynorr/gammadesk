"""Desearch (SN22): web/social search + extraction. Balance is free; paid ops gated."""

from __future__ import annotations

from decimal import Decimal
from urllib.parse import quote as _urlquote

from gammadesk.services.base import BaseServiceAdapter, PaidCallResult, paid_operation_blocked
from gammadesk.utils.errors import ValidationError
from gammadesk.wallet.safety import require_financial_authorization

API_BASE = "https://api.desearch.ai"


class DesearchAdapter(BaseServiceAdapter):
    name = "desearch"
    balance_uses_hotkey_query = False
    fallback_balance_url = f"{API_BASE}/desearch/balance"

    # --- free: pricing ---------------------------------------------------------
    def pricing(self) -> dict:
        status, data, _ = self._public_get(f"{API_BASE}/pricing.json", operation="pricing")
        if not isinstance(data, dict) or status != 200:
            return {"error": f"pricing unavailable (http {status})"}
        return data

    def web_search_unit_cost_usd(self) -> Decimal | None:
        """Per-search price from pricing.json ('Web Search: $0.1 per 100 searches')."""
        data = self.pricing()
        for prod in data.get("products", []) if isinstance(data, dict) else []:
            if isinstance(prod, dict) and str(prod.get("name", "")).lower() == "web search":
                try:
                    price = Decimal(str(prod.get("price_usd")))
                    unit_size = Decimal(str(prod.get("unit_size") or 100))
                    return price / unit_size
                except Exception:
                    return None
        return None

    # --- paid preview (never executed here) -------------------------------------
    def prepare_web_search(self, query: str, start: int | None = None) -> dict:
        path = f"/web?query={_urlquote(query)}"
        if start is not None:
            path += f"&start={int(start)}"
        return {
            "operation": "web_search",
            "method": "GET",
            "path": path,
            "signed": True,
            "requires": "gamma credit for this hotkey (btauth/1 signed request)",
            "cost_estimate_usd_per_search": str(self.web_search_unit_cost_usd() or "unknown"),
            "executed": False,
            "note": "Paid operation gated: awaiting wallet-owner authorization (docs/gamma-payments.md).",
        }

    # --- paid (gated by wallet-owner authorization) ------------------------------
    def web_search(
        self, query: str, start: int | None = None, *, max_cost_usd: Decimal, network: str
    ) -> PaidCallResult:
        """Paid GET /web?query=...; refused unless the owner scope matches exactly."""
        scope = self.paid_call_scope(
            "desearch.web_search", max_cost_usd=max_cost_usd, network=network
        )
        require_financial_authorization(scope, no_effect="No paid request was sent.")
        estimate = self.web_search_unit_cost_usd()
        if estimate is not None and estimate > max_cost_usd:
            raise ValidationError(
                f"estimated cost {estimate} USD exceeds max_cost_usd {max_cost_usd} USD",
                remediation="Raise --max-cost-usd deliberately and update the authorization scope, or skip the call.",
            )
        path = f"/web?query={_urlquote(query)}"
        if start is not None:
            path += f"&start={int(start)}"
        status, data, latency_ms, err = self._signed_request("GET", f"{API_BASE}{path}")
        return self._paid_result("desearch.web_search", status, data, latency_ms, err)

    def search(self, query: str):
        raise paid_operation_blocked("desearch.search")

    def extract(self, url: str):
        raise paid_operation_blocked("desearch.extract")
