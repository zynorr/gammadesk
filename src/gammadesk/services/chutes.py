"""Chutes (SN64): OpenAI-compatible inference paid with gamma."""

from __future__ import annotations

from gammadesk.services.base import BaseServiceAdapter, paid_operation_blocked

GAMMA_BASE = "https://api.chutes.ai"
FALLBACK_CHAT_ENDPOINT = "https://llm.chutes.ai/v1/chat/completions"


class ChutesAdapter(BaseServiceAdapter):
    name = "chutes"
    balance_uses_hotkey_query = False
    fallback_balance_url = f"{GAMMA_BASE}/gamma/balance"

    def models(self) -> list[dict]:
        """Signed gamma model catalog (USD + TAO prices)."""
        status, data, _ = self._signed_get(
            f"{GAMMA_BASE}/gamma/models", include_hotkey_query=False, operation="models"
        )
        if status == 200 and isinstance(data, dict):
            rows = data.get("data") if isinstance(data.get("data"), list) else []
            out = []
            for m in rows:
                if not isinstance(m, dict):
                    continue
                price = m.get("price") if isinstance(m.get("price"), dict) else {}
                inp = (price.get("input") or {}).get("usd") if isinstance(price.get("input"), dict) else None
                outp = (price.get("output") or {}).get("usd") if isinstance(price.get("output"), dict) else None
                out.append(
                    {
                        "id": m.get("id"),
                        "input_usd_per_mtok": inp,
                        "output_usd_per_mtok": outp,
                    }
                )
            return out
        return []

    def chat_endpoint(self) -> str:
        return FALLBACK_CHAT_ENDPOINT

    def prepare_chat(self, model: str, messages: list[dict]) -> dict:
        return {
            "operation": "chat_completions",
            "method": "POST",
            "url": self.chat_endpoint(),
            "model": model,
            "messages": messages,
            "signed": True,
            "requires": "gamma credit for this hotkey (btauth/1 signed request)",
            "executed": False,
            "note": "Paid operation gated: awaiting wallet-owner authorization (docs/gamma-payments.md).",
        }

    def chat(self, model: str, messages: list[dict]):
        raise paid_operation_blocked("chutes.chat_completions")
