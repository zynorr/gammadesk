"""Regression tests: adapter must validate manifest-declared URLs before use.

A malicious manifest could otherwise point `balance_url` at localhost or a
private address and collect btauth/1-signed requests (SSRF via signed GET).
The safety check runs before the wallet requirement and before any HTTP call.
"""

from __future__ import annotations

import pytest

from gammadesk.registry.models import NormalizedService
from gammadesk.services.desearch import DesearchAdapter
from gammadesk.utils.errors import SecurityViolation

pytestmark = pytest.mark.security

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"


def _ref(url: str) -> NormalizedService:
    return NormalizedService(
        netuid=22,
        subnet_name="Desearch",
        service_name="Desearch",
        service_hotkey=DESEARCH_HK,
        manifest_url="https://www.desearch.ai/services.json",
        gamma=True,
        btauth=True,
        balance_url=url,
        verification="manifest_ok",
        last_checked="test",
    )


@pytest.mark.parametrize(
    "url",
    [
        "http://api.desearch.ai/desearch/balance",  # plain http downgrade
        "https://127.0.0.1/balance",
        "https://10.0.0.5/balance",
        "https://192.168.1.10/balance",
        "https://169.254.169.254/latest/meta-data",
        "https://[::1]/balance",
        "https://localhost/balance",
    ],
)
def test_signed_adapter_rejects_unsafe_declared_url(url):
    adapter = DesearchAdapter(_ref(url))  # no wallet: safety check must fire first
    with pytest.raises(SecurityViolation):
        adapter.balance()


def test_adapter_error_is_classified_not_silently_ignored():
    adapter = DesearchAdapter(_ref("http://127.0.0.1/balance"))
    with pytest.raises(SecurityViolation) as excinfo:
        adapter.balance()
    assert excinfo.value.exit_code == 5
    assert "manifest" in (excinfo.value.remediation or "").lower()
