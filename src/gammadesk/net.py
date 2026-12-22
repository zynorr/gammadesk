"""Connection-level destination pinning for outbound HTTP (DNS-rebinding defense).

URL validation alone is a check-then-use pattern: the HTTP client would
resolve the hostname again at connect time, and a malicious DNS server could
answer public during validation and private at connect time.

``PinnedIPTransport`` removes that second resolution: it resolves the hostname
once, rejects if any returned address is private, connects to the validated IP
literal, and keeps the original hostname for TLS (SNI + certificate
verification via httpcore's ``sni_hostname`` extension) and for the HTTP
``Host`` header. Every request — including each redirect hop, which the
fetcher validates separately — is resolved and pinned independently, so a
rebinding answer on a later request fails closed.

Callers disable keep-alive pooling (``max_keepalive_connections=0`` in the
factory) so a TLS session established for one hostname is never reused for a
different hostname that happens to share an IP.
"""

from __future__ import annotations

import ipaddress
import socket

import httpx

from gammadesk.utils.errors import SecurityViolation
from gammadesk.utils.validation import is_private_ip

_PIN_REMEDIATION = (
    "Pinned connections refuse private/loopback/link-local destinations. "
    "If this is a legitimate service, report the manifest or check DNS."
)


def _host_header(url: httpx.URL) -> str:
    netloc = url.netloc
    return netloc.decode("ascii") if isinstance(netloc, (bytes, bytearray)) else str(netloc)


class PinnedIPTransport(httpx.HTTPTransport):
    """HTTPTransport that connects only to the address it validated."""

    def __init__(self, *, resolver=socket.getaddrinfo, **kwargs) -> None:
        super().__init__(**kwargs)
        self._resolver = resolver

    def _resolve(self, host: str, port: int) -> list[str]:
        try:
            literal = ipaddress.ip_address(host)
        except ValueError:
            literal = None
        if literal is not None:
            if is_private_ip(literal):
                raise SecurityViolation(
                    f"refusing private destination {literal}", remediation=_PIN_REMEDIATION
                )
            return [str(literal)]
        try:
            infos = self._resolver(host, port, proto=socket.IPPROTO_TCP)
        except Exception as exc:
            raise httpx.ConnectError(f"dns_fail_{type(exc).__name__}: {host}") from exc
        addrs: list[str] = []
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if is_private_ip(ip):
                raise SecurityViolation(
                    f"refusing resolution to private address {ip} for {host}",
                    remediation=_PIN_REMEDIATION,
                )
            addrs.append(str(ip))
        if not addrs:
            raise httpx.ConnectError(f"dns_fail_no_addresses: {host}")
        return addrs

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        host = request.url.host
        port = request.url.port or (443 if request.url.scheme == "https" else 80)
        addresses = self._resolve(host, port)  # every address validated before use
        original_host_header = _host_header(request.url)
        try:
            ipaddress.ip_address(host)
            is_literal = True
        except ValueError:
            is_literal = False

        last_exc: httpx.ConnectError | httpx.ConnectTimeout | None = None
        for addr in addresses:
            # Sequential fallback across the validated addresses only. Connect
            # failures happen before any request bytes are sent, so trying the
            # next pinned address is safe for the idempotent GETs GammaDesk makes.
            url = request.url.copy_with(host=addr)
            headers = request.headers.copy()
            headers["host"] = original_host_header
            extensions = dict(request.extensions)
            if not is_literal:
                # Pin keeps TLS SNI + cert hostname verification on the real name.
                extensions["sni_hostname"] = host
            pinned = httpx.Request(
                request.method, url, headers=headers, stream=request.stream, extensions=extensions
            )
            try:
                return super().handle_request(pinned)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                last_exc = exc
        if last_exc is not None:
            raise last_exc
        raise httpx.ConnectError(f"dns_fail_no_addresses: {host}")


def safe_http_client(
    *,
    timeout: float = 20.0,
    headers: dict | None = None,
    follow_redirects: bool = False,
) -> httpx.Client:
    """Client whose transport pins every request to its validated IP."""
    return httpx.Client(
        timeout=httpx.Timeout(timeout),
        follow_redirects=follow_redirects,
        headers=headers or {},
        transport=PinnedIPTransport(limits=httpx.Limits(max_keepalive_connections=0)),
    )
