"""Hardened manifest fetcher.

Protections (validated in the Phase 2 audit):
- HTTPS only (never downgraded to HTTP)
- DNS resolution check: reject private / loopback / link-local destinations
- Every redirect hop is re-validated (no open-redirect SSRF)
- Max 3 redirects, 10s timeout, 1 MB response cap
- Conditional requests (ETag / If-Modified-Since) for cheap refresh
"""

from __future__ import annotations

import socket
import time
from dataclasses import dataclass, field
from urllib.parse import urljoin

import httpx

from gammadesk.net import PinnedIPTransport
from gammadesk.registry.security import (
    ACCEPT_JSON,
    FETCH_TIMEOUT_S,
    MAX_MANIFEST_BYTES,
    MAX_REDIRECTS,
    USER_AGENT,
    url_safety_issues,
)

_REDIRECT_CODES = {301, 302, 303, 307, 308}


@dataclass
class FetchResult:
    url: str
    status: int | None = None
    final_url: str | None = None
    content_type: str | None = None
    body: bytes | None = None
    etag: str | None = None
    last_modified: str | None = None
    redirects: list[str] = field(default_factory=list)
    elapsed_ms: int = 0
    error: str | None = None
    not_modified: bool = False


def safety_issues_with_retry(
    url: str,
    *,
    resolver=socket.getaddrinfo,
    attempts: int = 3,
    delay: float = 0.25,
) -> list[str]:
    """URL safety check with a bounded retry for transient DNS failures only.

    DNS servers under load can transiently fail (EAI_AGAIN) while the host is
    perfectly public; treating that as an unsafe URL flakes discovery. We retry
    only when every issue is a `dns_fail_*` marker. Any security-relevant issue
    (scheme, userinfo, private IP) is returned immediately without retry.
    """
    issues = url_safety_issues(url, resolver=resolver)
    tries = 1
    while tries < attempts and issues and all(i.startswith("dns_fail") for i in issues):
        time.sleep(delay)
        issues = url_safety_issues(url, resolver=resolver)
        tries += 1
    return issues


class HttpFetcher:
    def __init__(
        self,
        *,
        timeout: float = FETCH_TIMEOUT_S,
        max_bytes: int = MAX_MANIFEST_BYTES,
        max_redirects: int = MAX_REDIRECTS,
        user_agent: str = USER_AGENT,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.timeout = timeout
        self.max_bytes = max_bytes
        self.max_redirects = max_redirects
        self.user_agent = user_agent
        # Test seam: allows httpx.MockTransport in offline unit tests without
        # weakening production behaviour (defaults to real network transport).
        self.transport = transport

    def fetch(
        self,
        url: str,
        *,
        etag: str | None = None,
        last_modified: str | None = None,
        resolver=socket.getaddrinfo,
    ) -> FetchResult:
        t0 = time.time()
        current = url
        redirects: list[str] = []
        headers = {"User-Agent": self.user_agent, "Accept": ACCEPT_JSON}
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified

        try:
            transport = (
                self.transport
                if self.transport is not None
                else PinnedIPTransport(
                    resolver=resolver, limits=httpx.Limits(max_keepalive_connections=0)
                )
            )
            with httpx.Client(
                follow_redirects=False,
                timeout=httpx.Timeout(self.timeout),
                transport=transport,
            ) as client:
                for _hop in range(self.max_redirects + 1):
                    issues = safety_issues_with_retry(current, resolver=resolver)
                    if issues:
                        return FetchResult(
                            url=url,
                            error="unsafe_url:" + ",".join(issues),
                            elapsed_ms=int((time.time() - t0) * 1000),
                        )
                    with client.stream("GET", current, headers=headers) as resp:
                        if resp.status_code in _REDIRECT_CODES:
                            loc = resp.headers.get("location")
                            if not loc:
                                return FetchResult(
                                    url=url,
                                    status=resp.status_code,
                                    error="redirect_without_location",
                                    elapsed_ms=int((time.time() - t0) * 1000),
                                )
                            redirects.append(current)
                            current = urljoin(current, loc)
                            continue
                        if resp.status_code == 304:
                            return FetchResult(
                                url=url,
                                status=304,
                                final_url=current,
                                etag=etag,
                                last_modified=last_modified,
                                redirects=redirects,
                                not_modified=True,
                                elapsed_ms=int((time.time() - t0) * 1000),
                            )
                        body = b""
                        for chunk in resp.iter_bytes():
                            body += chunk
                            if len(body) > self.max_bytes:
                                return FetchResult(
                                    url=url,
                                    status=resp.status_code,
                                    final_url=str(resp.url),
                                    error="rejected_oversize",
                                    elapsed_ms=int((time.time() - t0) * 1000),
                                )
                        return FetchResult(
                            url=url,
                            status=resp.status_code,
                            final_url=str(resp.url),
                            content_type=resp.headers.get("content-type"),
                            body=body,
                            etag=resp.headers.get("etag"),
                            last_modified=resp.headers.get("last-modified"),
                            redirects=redirects,
                            elapsed_ms=int((time.time() - t0) * 1000),
                        )
                return FetchResult(
                    url=url,
                    error="too_many_redirects",
                    redirects=redirects,
                    elapsed_ms=int((time.time() - t0) * 1000),
                )
        except httpx.HTTPError as exc:
            return FetchResult(
                url=url,
                error=f"{type(exc).__name__}: {str(exc)[:160]}",
                elapsed_ms=int((time.time() - t0) * 1000),
            )
        except Exception as exc:  # defensive: fetcher must never crash callers
            return FetchResult(
                url=url,
                error=f"{type(exc).__name__}: {str(exc)[:160]}",
                elapsed_ms=int((time.time() - t0) * 1000),
            )
