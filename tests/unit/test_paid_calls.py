"""Paid-call gate: exact-scope authorization, signed request construction, ledger receipts."""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from gammadesk.registry.models import NormalizedService
from gammadesk.services import base as svc_base
from gammadesk.services.chutes import ChutesAdapter
from gammadesk.services.desearch import DesearchAdapter
from gammadesk.utils.errors import FinancialAuthorizationRequired, ValidationError

pytestmark = pytest.mark.unit

SERVICE_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"
CHUTES_HK = "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV"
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


def _svc(netuid: int, hotkey: str) -> NormalizedService:
    return NormalizedService(
        netuid=netuid,
        subnet_name=f"SN{netuid}",
        service_hotkey=hotkey,
        manifest_url="https://example.test/services.json",
        gamma=True,
        btauth=True,
        verification="manifest_ok",
        last_checked="2026-12-22T00:00:00Z",
    )


def _write_auth(gd_home, scope: dict) -> None:
    auth = {"approved_by": "test-owner", "scope": scope}
    (gd_home / "authorization.json").write_text(json.dumps(auth), encoding="utf-8")


DESEARCH_SCOPE = {
    "action": "paid_api_call",
    "operation": "desearch.web_search",
    "netuid": 22,
    "service_hotkey": SERVICE_HK,
    "hotkey": USER_HK,
    "max_cost_usd": "0.05",
    "network": "finney",
}

CHUTES_SCOPE = {
    "action": "paid_api_call",
    "operation": "chutes.chat_completions",
    "netuid": 64,
    "service_hotkey": CHUTES_HK,
    "hotkey": USER_HK,
    "max_cost_usd": "0.02",
    "network": "finney",
}


def _desearch(recorder=None) -> DesearchAdapter:
    return DesearchAdapter(_svc(22, SERVICE_HK), wallet=_Wallet(), recorder=recorder)


def test_paid_call_refused_without_authorization(gd_home, monkeypatch):
    adapter = _desearch()
    called: list[int] = []
    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(
        adapter, "_http_get", lambda *a, **k: called.append(1) or (200, {}, 1, None)
    )
    with pytest.raises(FinancialAuthorizationRequired) as excinfo:
        adapter.web_search("bittensor", max_cost_usd=Decimal("0.05"), network="finney")
    assert "No paid request was sent" in str(excinfo.value)
    assert called == []


def test_paid_call_scope_mismatch_is_refused(gd_home):
    _write_auth(gd_home, dict(DESEARCH_SCOPE, max_cost_usd="0.10"))
    with pytest.raises(FinancialAuthorizationRequired):
        _desearch().web_search("x", max_cost_usd=Decimal("0.05"), network="finney")


def test_desearch_paid_call_signs_exact_request_and_records_receipt(gd_home, monkeypatch):
    _write_auth(gd_home, DESEARCH_SCOPE)
    recorder = _Recorder()
    adapter = _desearch(recorder)
    signed: dict = {}
    seen: dict = {}

    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(
        DesearchAdapter, "web_search_unit_cost_usd", lambda self: Decimal("0.001")
    )

    def fake_sign(wallet, *, method, path, body, receiver_ss58):
        signed.update(method=method, path=path, body=body, receiver=receiver_ss58)
        return {"X-Bittensor-Hotkey": USER_HK}

    monkeypatch.setattr(svc_base, "signed_headers", fake_sign)

    def fake_http(self, url, *, headers=None, method="GET", body=b""):
        seen.update(url=url, method=method, body=body)
        return 200, {"results": [{"title": "t"}], "cost_usd": "0.001"}, 21, None

    monkeypatch.setattr(svc_base.BaseServiceAdapter, "_http_get", fake_http)

    res = adapter.web_search(
        "bittensor tao", start=5, max_cost_usd=Decimal("0.05"), network="finney"
    )

    assert signed["method"] == "GET"
    assert signed["path"] == "/web?query=bittensor%20tao&start=5"
    assert signed["body"] == b""
    assert signed["receiver"] == SERVICE_HK
    assert seen["url"] == "https://api.desearch.ai/web?query=bittensor%20tao&start=5"
    assert res.http_status == 200
    assert res.verification == "http_observation"
    assert res.cost_usd_reported == "0.001"
    assert res.payment_status == "charged_service_credit"
    assert res.error is None
    assert res.data["results"] == [{"title": "t"}]
    assert recorder.http_calls[0]["operation"] == "desearch.web_search"
    assert recorder.http_calls[0]["cost_source"] == "body"
    assert recorder.http_calls[0]["payment_status"] == "charged_service_credit"


def test_desearch_refuses_when_estimate_exceeds_cap(gd_home, monkeypatch):
    _write_auth(gd_home, DESEARCH_SCOPE)
    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(
        DesearchAdapter, "web_search_unit_cost_usd", lambda self: Decimal("1.00")
    )
    called: list[int] = []
    monkeypatch.setattr(
        svc_base.BaseServiceAdapter,
        "_http_get",
        lambda *a, **k: called.append(1) or (200, {}, 1, None),
    )
    with pytest.raises(ValidationError):
        _desearch().web_search("x", max_cost_usd=Decimal("0.05"), network="finney")
    assert called == []


def test_chutes_chat_posts_json_and_records_receipt(gd_home, monkeypatch):
    _write_auth(gd_home, CHUTES_SCOPE)
    recorder = _Recorder()
    adapter = ChutesAdapter(_svc(64, CHUTES_HK), wallet=_Wallet(), recorder=recorder)
    signed: dict = {}
    seen: dict = {}

    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)

    def fake_sign(wallet, *, method, path, body, receiver_ss58):
        signed.update(method=method, path=path, body=body, receiver=receiver_ss58)
        return {"X-Bittensor-Hotkey": USER_HK}

    monkeypatch.setattr(svc_base, "signed_headers", fake_sign)

    def fake_http(self, url, *, headers=None, method="GET", body=b""):
        seen.update(url=url, method=method, body=body, headers=headers)
        return 200, {"choices": [{"message": {"content": "hi"}}]}, 30, None

    monkeypatch.setattr(svc_base.BaseServiceAdapter, "_http_get", fake_http)

    messages = [{"role": "user", "content": "hello"}]
    res = adapter.chat("my-model", messages, max_cost_usd=Decimal("0.02"), network="finney")

    assert signed["method"] == "POST"
    assert signed["path"] == "/v1/chat/completions"
    assert signed["receiver"] == CHUTES_HK
    assert json.loads(signed["body"]) == {"model": "my-model", "messages": messages}
    assert seen["url"] == "https://llm.chutes.ai/v1/chat/completions"
    assert seen["method"] == "POST"
    assert seen["headers"]["Content-Type"] == "application/json"
    assert res.http_status == 200
    assert res.payment_status == "unknown"
    assert res.cost_usd_reported is None
    assert res.error is None
    assert res.data["choices"][0]["message"]["content"] == "hi"
    assert recorder.http_calls[0]["operation"] == "chutes.chat_completions"
    assert recorder.http_calls[0]["payment_status"] == "unknown"


def test_paid_call_402_is_classified_without_charge(gd_home, monkeypatch):
    _write_auth(gd_home, DESEARCH_SCOPE)
    recorder = _Recorder()
    adapter = _desearch(recorder)
    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(
        DesearchAdapter, "web_search_unit_cost_usd", lambda self: Decimal("0.001")
    )
    monkeypatch.setattr(
        svc_base, "signed_headers", lambda *a, **k: {"X-Bittensor-Hotkey": USER_HK}
    )
    monkeypatch.setattr(
        svc_base.BaseServiceAdapter,
        "_http_get",
        lambda *a, **k: (402, {"error": "insufficient_balance"}, 10, None),
    )
    res = adapter.web_search("x", max_cost_usd=Decimal("0.05"), network="finney")
    assert res.http_status == 402
    assert res.error is not None and "http_402" in res.error
    assert res.payment_status == "not_charged"
    assert recorder.http_calls[0]["payment_status"] == "not_charged"
