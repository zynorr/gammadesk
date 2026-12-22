"""btauth/1 security tests: golden vectors, roundtrip, negative matrix (offline).

Preserves the Phase 2 15/15 negative-test result at the SDK level.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import time

import pytest

from gammadesk.utils.validation import b58decode
from gammadesk.wallet.signer import log_safe_headers, signed_headers

bt = pytest.importorskip("bittensor")

pytestmark = pytest.mark.security

ALICE = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
BOB = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"
ED_ALICE = "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu"
BODY = b'{"prompt": "hello"}'


def test_golden_payload_sr25519_matches_docs():
    payload = bt.http_auth.build_payload(
        scheme="sr25519",
        method="POST",
        path="/generate?stream=false",
        body=BODY,
        nonce_ns=1752076800000000000,
        sender_ss58=ALICE,
        receiver_ss58=BOB,
    )
    expected = "\n".join(
        [
            "btauth/1",
            "sr25519",
            "POST",
            "/generate?stream=false",
            "341c57448e531310fbbe83f44cea2a5e838bd9e8a6b82b269f01d0dbbc23c3cc",
            "1752076800000000000",
            ALICE,
            BOB,
        ]
    )
    assert hashlib.sha256(BODY).hexdigest() == "341c57448e531310fbbe83f44cea2a5e838bd9e8a6b82b269f01d0dbbc23c3cc"
    assert payload.decode() == expected


def test_ed25519_pinned_signature_verifies_cross_implementation():
    pytest.importorskip("cryptography")
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    payload = bt.http_auth.build_payload(
        scheme="ed25519",
        method="POST",
        path="/generate?stream=false",
        body=BODY,
        nonce_ns=1752076800000000000,
        sender_ss58=ED_ALICE,
        receiver_ss58=BOB,
    )
    pub = b58decode(ED_ALICE)[1:33]
    pinned_sig = bytes.fromhex(
        "1a6b631988bf1f7ea093ab9d5acf61f05c316d0b0e428b24b487b75a5f6ee0e1"
        "a56a26918fdf871b6cf09437e6588023a4ce423cf622621b2a7feee17612f704"
    )
    Ed25519PublicKey.from_public_bytes(pub).verify(pinned_sig, payload)  # raises on failure


@pytest.fixture(scope="module")
def test_wallet(tmp_path_factory):
    p = tmp_path_factory.mktemp("wallets")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        w = bt.wallets.create(name="gdt", hotkey="gdt", path=str(p), use_password=False)
    return w


def test_signed_headers_and_roundtrip(test_wallet):
    hot = test_wallet.hotkey.ss58_address
    headers = signed_headers(test_wallet, method="GET", path="/x", body=b"", receiver_ss58=hot)
    assert set(headers) == {
        "X-Bittensor-Version",
        "X-Bittensor-Hotkey",
        "X-Bittensor-Nonce",
        "X-Bittensor-Signature",
        "X-Bittensor-Receiver",
    }
    store = bt.http_auth.InMemoryNonceStore()
    caller = bt.http_auth.verify(
        headers,
        b"",
        method="GET",
        path="/x",
        self_hotkey_ss58=hot,
        expected_crypto_type=bt.CRYPTO_SR25519,
        nonce_store=store,
    )
    assert caller.hotkey_ss58 == hot
    # redaction for logs
    safe = log_safe_headers(headers)
    assert "REDACTED" in safe["X-Bittensor-Signature"]


def test_negative_matrix(test_wallet):
    hot = test_wallet.hotkey.ss58_address
    store = bt.http_auth.InMemoryNonceStore()
    headers = signed_headers(test_wallet, method="GET", path="/x", body=b"", receiver_ss58=hot)

    def verify(hdrs, body, method, path, self_hot=hot, st=None):
        return bt.http_auth.verify(
            hdrs,
            body,
            method=method,
            path=path,
            self_hotkey_ss58=self_hot,
            expected_crypto_type=bt.CRYPTO_SR25519,
            nonce_store=st or bt.http_auth.InMemoryNonceStore(),
        )

    # positive first (consumes nonce in the shared store)
    verify(headers, b"", "GET", "/x", st=store)
    cases = []
    # replay
    cases.append(("replay", lambda: verify(headers, b"", "GET", "/x", st=store), "already accepted"))
    # wrong receiver
    cases.append(("wrong_receiver", lambda: verify(headers, b"", "GET", "/x", self_hot=BOB), "receiving"))
    # method mismatch
    cases.append(("method", lambda: verify(headers, b"", "POST", "/x"), "signature"))
    # path mismatch
    cases.append(("path", lambda: verify(headers, b"", "GET", "/x?y=1"), "signature"))
    # body tamper
    cases.append(("body", lambda: verify(headers, b"x", "GET", "/x"), "signature"))
    # stale nonce
    stale = signed_headers(test_wallet, method="GET", path="/x", body=b"", receiver_ss58=hot, nonce_ns=time.time_ns() - 60 * 10**9)
    cases.append(("stale", lambda: verify(stale, b"", "GET", "/x"), "freshness"))
    # future nonce
    fut = signed_headers(test_wallet, method="GET", path="/x", body=b"", receiver_ss58=hot, nonce_ns=time.time_ns() + 5 * 10**9)
    cases.append(("future", lambda: verify(fut, b"", "GET", "/x"), "future"))
    # missing header
    missing = dict(headers)
    missing.pop("X-Bittensor-Signature")
    cases.append(("missing_header", lambda: verify(missing, b"", "GET", "/x"), "missing"))

    for name, fn, needle in cases:
        with pytest.raises(Exception) as excinfo:
            fn()
        assert needle in str(excinfo.value).lower(), (name, str(excinfo.value))
