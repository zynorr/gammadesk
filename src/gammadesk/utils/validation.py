"""Validation primitives: SS58, netuid, decimal amounts, URL safety.

Pure-Python (no network for SS58/netuid/amount checks; URL checks accept an
injectable resolver so unit tests stay offline).
"""

from __future__ import annotations

import hashlib
import ipaddress
import re
import socket
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse

from gammadesk.utils.errors import ValidationError

BASE58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BASE58_INDEX = {c: i for i, c in enumerate(BASE58_ALPHABET)}

SS58_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{47,49}$")
MIN_SPEND_GAMMA = Decimal("0.1")
MAX_NETUID = 65535
_NAT64_WELLKNOWN = ipaddress.ip_network("64:ff9b::/96")


def b58decode(s: str) -> bytes:
    n = 0
    for ch in s:
        if ch not in _BASE58_INDEX:
            raise ValueError("invalid base58 character")
        n = n * 58 + _BASE58_INDEX[ch]
    body = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    pad = 0
    for ch in s:
        if ch == "1":
            pad += 1
        else:
            break
    return b"\x00" * pad + body


def _ss58_checksum(payload: bytes) -> bytes:
    return hashlib.blake2b(b"SS58PRE" + payload, digest_size=64).digest()[:2]


def is_valid_ss58(addr: str) -> bool:
    """Validate a 32-byte-account SS58 address including checksum."""
    if not isinstance(addr, str) or not SS58_RE.match(addr):
        return False
    try:
        raw = b58decode(addr)
    except ValueError:
        return False
    # 1-byte prefix (0..63) + 32-byte account + 2-byte checksum = 35 bytes
    if len(raw) != 35:
        return False
    if raw[0] > 63:  # multi-byte prefixes not used by Bittensor accounts
        return False
    payload, checksum = raw[:33], raw[33:35]
    return _ss58_checksum(payload) == checksum


def validate_ss58(addr: str, field: str = "address") -> str:
    if not is_valid_ss58(addr):
        raise ValidationError(
            f"Invalid SS58 {field}: {addr!r}",
            remediation="Provide a valid SS58 address (48 chars, checksum verified), e.g. a hotkey from `gammadesk wallet select`.",
        )
    return addr


def validate_netuid(value: int, *, allow_root: bool = False) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValidationError(f"netuid must be an integer, got {value!r}")
    if value < 0 or value > MAX_NETUID:
        raise ValidationError(
            f"netuid {value} out of range 0..{MAX_NETUID}",
            remediation="NetUIDs are 16-bit integers. Use a registered subnet id from `gammadesk discover`.",
        )
    if value == 0 and not allow_root:
        raise ValidationError(
            "netuid 0 (root) has no gamma services",
            remediation="Gamma services exist on non-root subnets. Pick the service NetUID from `gammadesk discover`.",
        )
    return value


def parse_positive_decimal(value: object, field: str = "amount") -> Decimal:
    try:
        d = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(
            f"{field} is not a valid decimal number: {value!r}",
            remediation="Use a plain decimal string such as 0.01.",
        ) from exc
    if not d.is_finite() or d <= 0:
        raise ValidationError(f"{field} must be a positive finite number, got {value!r}")
    return d


def validate_min_gamma_spend(amount: Decimal) -> Decimal:
    if amount < MIN_SPEND_GAMMA:
        raise ValidationError(
            f"gamma spend {amount} is below the chain minimum of {MIN_SPEND_GAMMA} gamma",
            remediation="Spend at least 0.1 gamma per operation (or empty the whole deposit).",
        )
    return amount


def is_private_ip(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """True for any non-public destination (SSRF guard).

    Handles IPv4-mapped IPv6 and the RFC 6052 well-known NAT64 prefix
    (64:ff9b::/96), which DNS64 networks such as WSL's return for public
    IPv4 hosts: the embedded IPv4 address is what actually gets contacted.
    The local-use NAT64 prefix 64:ff9b:1::/48 remains classified private.
    """
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        elif ip in _NAT64_WELLKNOWN:
            ip = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )



def check_url_safety(
    url: str,
    *,
    resolver=socket.getaddrinfo,
    allow_http: bool = False,
) -> list[str]:
    """Return a list of safety issues for a URL (empty list = safe).

    Rules: HTTPS only, no userinfo, hostname must resolve to public IPs only.
    """
    issues: list[str] = []
    try:
        u = urlparse(url)
    except Exception:
        return ["unparseable_url"]
    if u.scheme not in (("https", "http") if allow_http else ("https",)):
        issues.append(f"scheme_{u.scheme or 'missing'}_not_allowed")
    if u.username or u.password:
        issues.append("userinfo_present")
    host = u.hostname or ""
    if not host:
        issues.append("missing_host")
        return issues
    # Literal IPs bypass DNS
    try:
        lit = ipaddress.ip_address(host)
        if is_private_ip(lit):
            issues.append(f"private_ip_{lit}")
        return issues
    except ValueError:
        pass
    try:
        infos = resolver(host, None, proto=socket.IPPROTO_TCP)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if is_private_ip(ip):
                issues.append(f"private_ip_resolution_{ip}")
                break
    except Exception as exc:
        issues.append(f"dns_fail_{type(exc).__name__}")
    return issues
