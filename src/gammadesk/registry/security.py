"""Fetch-time URL safety (SSRF guard) and shared HTTP defaults."""

from __future__ import annotations

import socket

from gammadesk.utils.validation import check_url_safety

USER_AGENT = "gammadesk/{v} (+https://github.com/gammadesk; validation-safe)".format(v="0.1.0")
ACCEPT_JSON = "application/json, */*"
MAX_MANIFEST_BYTES = 1_000_000  # 1 MB
FETCH_TIMEOUT_S = 10.0
MAX_REDIRECTS = 3


def url_safety_issues(url: str, *, resolver=socket.getaddrinfo) -> list[str]:
    """Re-exported check used by fetcher and tests."""
    return check_url_safety(url, resolver=resolver, allow_http=False)
