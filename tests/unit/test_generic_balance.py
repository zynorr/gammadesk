"""Manifest-driven balance adapter: registry mapping, path conventions, echo, failures."""

from __future__ import annotations

import pytest

from gammadesk.registry.models import NormalizedService
from gammadesk.services import base as svc_base
from gammadesk.services.desearch import DesearchAdapter
from gammadesk.services.generic import ManifestBalanceAdapter
from gammadesk.services.registry import (
    GENERIC_BALANCE_NETUIDS,
    build_adapter_for_service,
    supports_balance,
)
from gammadesk.utils.errors import NotSupportedError

pytestmark = pytest.mark.unit

SERVICE_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"
USER_HK = "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s"


class _Hotkey:
    ss58_address = USER_HK


class _Wallet:
    hotkey = _Hotkey()


class _Recorder:
    def __init__(self) -> None:
        self.http_calls: list[dict] = []
        self.snapshots: list[dict] = []

    def record_http_call(self, **kw) -> None:
        self.http_calls.append(kw)

    def record_balance_snapshot(self, **kw) -> None:
        self.snapshots.append(kw)


def _svc(netuid: int) -> NormalizedService:
    return NormalizedService(
        netuid=netuid,
        subnet_name=f"SN{netuid}",
        service_hotkey=SERVICE_HK,
        manifest_url="https://example.test/services.json",
        gamma=True,
        btauth=True,
        balance_url="https://example.test/balance",
        verification="manifest_ok",
        last_checked="2026-12-22T00:00:00Z",
    )


def _patched_adapter(monkeypatch, netuid: int, response):
    seen: dict = {}
    adapter = build_adapter_for_service(_svc(netuid), wallet=_Wallet(), recorder=_Recorder())

    def fake_http(url, *, headers=None):
        seen["url"] = url
        seen["headers"] = headers
        return response

    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(svc_base, "signed_headers", lambda *a, **k: {"X-Bittensor-Hotkey": USER_HK})
    monkeypatch.setattr(adapter, "_http_get", fake_http)
    return adapter, seen


def test_registry_selects_named_or_manifest_adapter():
    assert len(GENERIC_BALANCE_NETUIDS) == 18
    assert isinstance(build_adapter_for_service(_svc(22)), DesearchAdapter)
    a23 = build_adapter_for_service(_svc(23))
    a34 = build_adapter_for_service(_svc(34))
    assert isinstance(a23, ManifestBalanceAdapter) and a23.balance_uses_hotkey_query is True
    assert isinstance(a34, ManifestBalanceAdapter) and a34.balance_uses_hotkey_query is False
    assert supports_balance(_svc(23)) is True
    assert supports_balance(_svc(9999)) is False
    with pytest.raises(NotSupportedError):
        build_adapter_for_service(_svc(9999))


def test_hotkey_query_service_signs_query_in_path(monkeypatch):
    body = {"hotkey": USER_HK, "credited_usd": "1.50", "used_usd": "0.25", "remaining_usd": "1.25"}
    adapter, seen = _patched_adapter(monkeypatch, 23, (200, body, 7, None))
    res = adapter.balance()
    assert res.http_status == 200 and res.verification == "signed_hotkey_echo"
    assert (res.credited_usd, res.used_usd, res.remaining_usd) == ("1.50", "0.25", "1.25")
    assert seen["url"] == f"https://example.test/balance?hotkey={USER_HK}"
    assert len(adapter.recorder.http_calls) == 1
    assert adapter.recorder.http_calls[0]["verification"] == "signed_hotkey_echo"
    assert len(adapter.recorder.snapshots) == 1


def test_bare_path_service_keeps_url_clean(monkeypatch):
    body = {"hotkey": USER_HK, "credited_usd": "0", "used_usd": "0", "remaining_usd": "0"}
    adapter, seen = _patched_adapter(monkeypatch, 34, (200, body, 4, None))
    res = adapter.balance()
    assert res.verification == "signed_hotkey_echo"
    assert "hotkey=" not in seen["url"]


def test_failed_balance_is_classified_and_not_snapshotted(monkeypatch):
    adapter, _ = _patched_adapter(
        monkeypatch, 23, (402, {"error": "insufficient_balance"}, 5, None)
    )
    res = adapter.balance()
    assert res.http_status == 402
    assert res.verification == "http_observation"
    assert res.error is not None and res.error.startswith("http_402")
    assert adapter.recorder.snapshots == []
