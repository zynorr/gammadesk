"""Offline fetcher tests via httpx.MockTransport (no network, no DNS).

Covers the hardened-fetch contract: https-only, per-hop redirect revalidation,
redirect cap, body cap, conditional 304, transport errors, and the bounded
DNS-retry used for transient resolver failures only.
"""

from __future__ import annotations

import httpx

from gammadesk.registry.fetcher import HttpFetcher, safety_issues_with_retry

URL = "https://api.example/m.json"


def public_resolver(_host, _port=None, proto=None):
    return [(2, 1, 6, "", ("93.184.216.34", 0))]


def test_fetch_ok_returns_body_and_metadata():
    def handler(request):
        return httpx.Response(
            200, content=b'{"version":1}', headers={"content-type": "application/json", "etag": 'W/"e1"'}
        )

    f = HttpFetcher(transport=httpx.MockTransport(handler))
    res = f.fetch(URL, resolver=public_resolver)
    assert res.status == 200 and res.body == b'{"version":1}' and res.error is None
    assert res.etag == 'W/"e1"'


def test_redirect_to_http_downgrade_is_rejected():
    def handler(request):
        return httpx.Response(302, headers={"location": "http://api.example/m.json"})

    f = HttpFetcher(transport=httpx.MockTransport(handler))
    res = f.fetch(URL, resolver=public_resolver)
    assert res.error is not None and res.error.startswith("unsafe_url")
    assert "scheme_http" in res.error


def test_redirect_loop_capped_at_max_redirects():
    def handler(request):
        return httpx.Response(302, headers={"location": str(request.url)})

    f = HttpFetcher(transport=httpx.MockTransport(handler), max_redirects=3)
    res = f.fetch(URL, resolver=public_resolver)
    assert res.error == "too_many_redirects"
    # 3 redirects are followed; the capped 4th hop is recorded as well.
    assert len(res.redirects) >= 3


def test_oversize_body_rejected():
    def handler(request):
        return httpx.Response(200, content=b"x" * 101)

    f = HttpFetcher(transport=httpx.MockTransport(handler), max_bytes=100)
    res = f.fetch(URL, resolver=public_resolver)
    assert res.error == "rejected_oversize"


def test_conditional_304_reports_not_modified():
    def handler(request):
        assert request.headers.get("if-none-match") == 'W/"e1"'
        return httpx.Response(304)

    f = HttpFetcher(transport=httpx.MockTransport(handler))
    res = f.fetch(URL, etag='W/"e1"', resolver=public_resolver)
    assert res.not_modified is True and res.status == 304


def test_private_literal_never_reaches_transport():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(200)

    f = HttpFetcher(transport=httpx.MockTransport(handler))
    res = f.fetch("https://10.0.0.1/m.json", resolver=public_resolver)
    assert res.error is not None and res.error.startswith("unsafe_url")
    assert calls["n"] == 0


def test_transport_error_is_classified():
    def handler(request):
        raise httpx.ConnectError("boom", request=request)

    f = HttpFetcher(transport=httpx.MockTransport(handler))
    res = f.fetch(URL, resolver=public_resolver)
    assert res.status is None and res.error and "ConnectError" in res.error


def test_dns_retry_recovers_from_transient_failure():
    calls = {"n": 0}

    def flaky(_host, _port=None, proto=None):
        calls["n"] += 1
        if calls["n"] < 3:
            raise OSError("EAI_AGAIN")
        return public_resolver(None)

    issues = safety_issues_with_retry(URL, resolver=flaky, attempts=3, delay=0.0)
    assert issues == [] and calls["n"] == 3


def test_dns_retry_exhausted_returns_dns_marker():
    def broken(_host, _port=None, proto=None):
        raise OSError("down")

    issues = safety_issues_with_retry(URL, resolver=broken, attempts=3, delay=0.0)
    assert any(i.startswith("dns_fail") for i in issues)


def test_dns_retry_not_applied_to_security_issues():
    calls = {"n": 0}

    def private(_host, _port=None, proto=None):
        calls["n"] += 1
        return [(2, 1, 6, "", ("10.0.0.1", 0))]

    issues = safety_issues_with_retry(URL, resolver=private, attempts=3, delay=0.0)
    assert any("private_ip" in i for i in issues)
    assert calls["n"] == 1  # security rejection is immediate, no retry
