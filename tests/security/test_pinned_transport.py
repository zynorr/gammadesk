"""Adversarial tests for connection-level IP pinning (DNS-rebinding defense).

We capture what the transport actually dispatches by patching the parent
``httpx.HTTPTransport.handle_request`` — proving the connection target is the
validated IP literal (not the hostname), while TLS SNI and the HTTP Host
header keep the real hostname. Rebinding scenarios use resolvers that change
answers between requests.
"""

from __future__ import annotations

import ipaddress

import httpx
import pytest

from gammadesk.net import PinnedIPTransport, safe_http_client
from gammadesk.utils.errors import SecurityViolation

pytestmark = pytest.mark.security

URL = "https://api.example/m.json"


def _resolver_for(*ips: str):
    def _resolve(host, port=None, proto=None):
        out = []
        for ip in ips:
            fam = 10 if ":" in ip else 2
            out.append((fam, 1, 6, "", (ip, 0)))
        return out

    return _resolve


def _capture_dispatch(monkeypatch):
    captured: list[httpx.Request] = []

    def fake(self, request):
        captured.append(request)
        return httpx.Response(200, json={"ok": True})

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", fake)
    return captured


def test_request_is_pinned_to_validated_ip(monkeypatch):
    captured = _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for("93.184.216.34"))
    resp = t.handle_request(httpx.Request("GET", URL + "?x=1"))
    assert resp.status_code == 200
    assert len(captured) == 1
    sent = captured[0]
    assert sent.url.host == "93.184.216.34"  # connection goes to the pinned IP
    assert sent.url.path == "/m.json" and sent.url.params.get("x") == "1"
    assert sent.headers["host"] == "api.example"  # Host header keeps hostname
    assert sent.extensions.get("sni_hostname") == "api.example"  # TLS SNI/cert name
    assert sent.method == "GET"


@pytest.mark.parametrize("ip", ["127.0.0.1", "10.0.0.5", "192.168.1.2", "169.254.169.254", "::1"])
def test_private_resolution_rejected_before_dispatch(monkeypatch, ip):
    captured = _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for(ip))
    with pytest.raises(SecurityViolation):
        t.handle_request(httpx.Request("GET", URL))
    assert captured == []  # never reached the network layer


def test_mixed_public_and_private_answers_rejected(monkeypatch):
    captured = _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for("93.184.216.34", "10.0.0.1"))
    with pytest.raises(SecurityViolation):
        t.handle_request(httpx.Request("GET", URL))
    assert captured == []


def test_dns_failure_is_connect_error_not_security_violation(monkeypatch):
    _capture_dispatch(monkeypatch)

    def broken(host, port=None, proto=None):
        raise OSError("EAI_AGAIN")

    t = PinnedIPTransport(resolver=broken)
    with pytest.raises(httpx.ConnectError):
        t.handle_request(httpx.Request("GET", URL))


def test_rebinding_between_requests_fails_closed(monkeypatch):
    """First answer public (pinned + connected); DNS then 'rebinds' to a
    private address — the next request re-resolves, re-validates and refuses."""
    captured = _capture_dispatch(monkeypatch)
    answers = iter([("93.184.216.34",), ("10.0.0.9",)])

    def flipping(host, port=None, proto=None):
        return _resolver_for(*next(answers))(host, port, proto)

    t = PinnedIPTransport(resolver=flipping)
    ok = t.handle_request(httpx.Request("GET", URL))
    assert ok.status_code == 200
    assert captured[-1].url.host == "93.184.216.34"
    with pytest.raises(SecurityViolation):
        t.handle_request(httpx.Request("GET", URL))
    assert len(captured) == 1  # the rebinding answer never reached the network


def test_nat64_public_embedded_ip_is_pinned_and_local_use_rejected(monkeypatch):
    captured = _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for("64:ff9b::d896:1001"))  # => 216.150.16.1
    t.handle_request(httpx.Request("GET", URL))
    assert ipaddress.ip_address(captured[-1].url.host) == ipaddress.ip_address("64:ff9b::d896:1001")
    t2 = PinnedIPTransport(resolver=_resolver_for("64:ff9b:1::1"))  # RFC 8215 local-use
    with pytest.raises(SecurityViolation):
        t2.handle_request(httpx.Request("GET", URL))


def test_literal_ip_host_kept_and_unpinned_sni_absent(monkeypatch):
    captured = _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for("10.0.0.1"))  # resolver must not matter
    t.handle_request(httpx.Request("GET", "https://93.184.216.34/m.json"))
    sent = captured[-1]
    assert sent.url.host == "93.184.216.34"
    assert sent.headers["host"] == "93.184.216.34"
    assert "sni_hostname" not in sent.extensions


def test_literal_private_ip_rejected(monkeypatch):
    _capture_dispatch(monkeypatch)
    t = PinnedIPTransport(resolver=_resolver_for("93.184.216.34"))
    with pytest.raises(SecurityViolation):
        t.handle_request(httpx.Request("GET", "https://127.0.0.1/m.json"))


def test_connect_failure_falls_back_to_next_validated_address(monkeypatch):
    """First validated address refuses the connection; the next validated
    address is tried (bounded to addresses that passed validation)."""
    seen: list[str] = []

    def fake(self, request):
        seen.append(request.url.host)
        if request.url.host == "93.184.216.34":
            raise httpx.ConnectError("first address down")
        return httpx.Response(200, json={"ok": True})

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", fake)
    t = PinnedIPTransport(resolver=_resolver_for("93.184.216.34", "93.184.216.35"))
    resp = t.handle_request(httpx.Request("GET", URL))
    assert resp.status_code == 200
    assert seen == ["93.184.216.34", "93.184.216.35"]


def test_connect_failure_with_single_address_raises(monkeypatch):
    def fake(self, request):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", fake)
    t = PinnedIPTransport(resolver=_resolver_for("93.184.216.34"))
    with pytest.raises(httpx.ConnectError):
        t.handle_request(httpx.Request("GET", URL))


def test_factory_and_adapter_clients_are_pinned():
    from gammadesk.registry.models import NormalizedService
    from gammadesk.services.desearch import DesearchAdapter

    client = safe_http_client()
    try:
        assert isinstance(client._transport, PinnedIPTransport)
    finally:
        client.close()
    ref = NormalizedService(
        netuid=22,
        subnet_name="Desearch",
        service_name="Desearch",
        service_hotkey="5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
        manifest_url="https://www.desearch.ai/services.json",
        gamma=True,
        btauth=True,
        balance_url="https://api.desearch.ai/desearch/balance",
        verification="manifest_ok",
        last_checked="t",
    )
    adapter_client = DesearchAdapter(ref)._client()
    try:
        assert isinstance(adapter_client._transport, PinnedIPTransport)
    finally:
        adapter_client.close()
