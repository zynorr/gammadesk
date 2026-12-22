"""btauth/1 request signing wrapper around ``bt.http_auth.sign``.

The signing path is checked against the SDK: sr25519 golden payload,
Ed25519 pinned-signature cross-check, sign/verify roundtrip and the negative
cases in tests/security/test_signer.py. GammaDesk signs locally; signatures
are never logged in full.
"""

from __future__ import annotations

from gammadesk.utils.logging import redact_headers
from gammadesk.utils.validation import validate_ss58

SIGNED_HEADER_KEYS = (
    "X-Bittensor-Version",
    "X-Bittensor-Hotkey",
    "X-Bittensor-Nonce",
    "X-Bittensor-Signature",
    "X-Bittensor-Receiver",
)


def signed_headers(
    wallet,
    *,
    method: str,
    path: str,
    body: bytes = b"",
    receiver_ss58: str,
    nonce_ns: int | None = None,
) -> dict[str, str]:
    """Sign exactly ``method`` + ``path`` (including any query string) + ``body``.

    ``path`` must be the request target exactly as it will be sent on the wire.
    ``nonce_ns`` exists for tests (stale/future nonce cases); production callers
    leave it unset so the SDK generates a fresh nonce.
    """
    validate_ss58(receiver_ss58, field="receiver hotkey")
    import bittensor as bt

    return bt.http_auth.sign(
        wallet,
        method=method.upper(),
        path=path,
        body=body,
        receiver_ss58=receiver_ss58,
        nonce_ns=nonce_ns,
    )


def log_safe_headers(headers: dict[str, str]) -> dict[str, str]:
    """Redacted view safe for logs/verbose output."""
    return redact_headers(dict(headers))
