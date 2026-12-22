"""SSRF guard tests (offline, injected resolver)."""

from __future__ import annotations

import pytest

from gammadesk.registry.security import url_safety_issues


def fake_resolver(ip: str):
    def _resolve(host, port, proto=None):
        family = 10 if ":" in ip else 2
        return [(family, 1, 6, "", (ip, 0))]

    return _resolve


PUBLIC = fake_resolver("93.184.216.34")
PRIVATE = fake_resolver("10.1.2.3")
LOOPBACK = fake_resolver("127.0.0.1")
LINK_LOCAL = fake_resolver("169.254.169.254")


def test_public_https_url_is_safe():
    assert url_safety_issues("https://api.desearch.ai/services.json", resolver=PUBLIC) == []


def test_http_scheme_rejected():
    issues = url_safety_issues("http://api.desearch.ai/services.json", resolver=PUBLIC)
    assert any("scheme_http" in i for i in issues)


def test_private_resolution_rejected():
    assert any("private_ip" in i for i in url_safety_issues("https://evil.example/m.json", resolver=PRIVATE))
    assert any("private_ip" in i for i in url_safety_issues("https://evil.example/m.json", resolver=LOOPBACK))
    assert any("private_ip" in i for i in url_safety_issues("https://evil.example/m.json", resolver=LINK_LOCAL))


@pytest.mark.parametrize(
    "url",
    [
        "https://127.0.0.1/m.json",
        "https://10.0.0.1/m.json",
        "https://192.168.1.5/m.json",
        "https://169.254.169.254/latest/meta-data",
        "https://[::1]/m.json",
    ],
)
def test_private_literal_ips_rejected(url):
    issues = url_safety_issues(url, resolver=PUBLIC)
    assert any("private_ip" in i for i in issues), (url, issues)


def test_userinfo_rejected():
    issues = url_safety_issues("https://user:pass@api.desearch.ai/m.json", resolver=PUBLIC)
    assert "userinfo_present" in issues


def test_dns_failure_flagged():
    def broken(host, port, proto=None):
        raise OSError("dns down")

    issues = url_safety_issues("https://api.desearch.ai/m.json", resolver=broken)
    assert any(i.startswith("dns_fail") for i in issues)


# --- NAT64 / DNS64 regression tests (WSL returns 64:ff9b::/96 answers) ---------

NAT64_PUBLIC = fake_resolver("64:ff9b::d896:1001")  # => 216.150.16.1 (public)
NAT64_PRIVATE = fake_resolver("64:ff9b::a00:1")  # => 10.0.0.1 (private)
NAT64_LOCAL_USE = fake_resolver("64:ff9b:1::1")  # RFC 8215 local-use: private


def test_nat64_public_embedded_ipv4_allowed():
    assert url_safety_issues("https://api.desearch.ai/services.json", resolver=NAT64_PUBLIC) == []


def test_nat64_private_embedded_ipv4_rejected():
    issues = url_safety_issues("https://evil.example/m.json", resolver=NAT64_PRIVATE)
    assert any("private_ip" in i for i in issues)


def test_nat64_local_use_prefix_rejected():
    issues = url_safety_issues("https://evil.example/m.json", resolver=NAT64_LOCAL_USE)
    assert any("private_ip" in i for i in issues)
