# Authentication

## Identity

GammaDesk signs with the hotkey you selected (`gammadesk wallet select <wallet> --hotkey <hotkey>`). The coldkey never signs anything in GammaDesk; it only names the wallet directory and is displayed as a public address. Private keys stay in `~/.bittensor/wallets` and are loaded through the official Bittensor SDK only at signing time.

## btauth/1

Every authenticated request carries five headers produced by `bt.http_auth.sign`:

`X-Bittensor-Version`, `X-Bittensor-Hotkey`, `X-Bittensor-Nonce`, `X-Bittensor-Signature`, `X-Bittensor-Receiver`.

The signature covers an eight-line canonical payload, in order:

```
btauth/1
sr25519
POST
/path?query=value
<sha256 hex of the exact body bytes>
<nonce in nanoseconds since the epoch>
<sender ss58>
<receiver ss58>
```

Points that matter in practice:

- The method line is uppercase; the path line is the request target exactly as sent, including any query string. Changing a byte of the path or body invalidates the signature.
- The nonce is fresh per request. Servers accept it once, up to 10 seconds old and at most 2 seconds in the future. Clock skew shows up as a `stale` rejection.
- The receiver is the service hotkey published on chain. A header captured for one service cannot be replayed against another.
- The signature is created locally. GammaDesk redacts signatures in debug logs and never writes them to the ledger.

## Per-service path conventions

Providers differ in where the hotkey appears:

| Service | Signed path |
|---|---|
| Desearch (22), Chutes (64) | Bare path, for example `/desearch/balance` |
| SayGM (28), Engy (53), Hippius (75), Targon (4) | Query part inside the signed path, for example `/gamma/balance?hotkey=<ss58>` |

Each adapter owns that detail. This is one reason the adapters exist as separate classes rather than one universal client.

## What a successful response looks like

Balance responses echo the hotkey: `{"hotkey": "5...", "credited_usd": "0.00", "used_usd": "0.00", "remaining_usd": "0.00"}`. When the echoed string equals the signing hotkey, GammaDesk records the receipt with `verification: signed_hotkey_echo`. A 200 with a different or missing hotkey is recorded as a plain observation, not as a verified identity match.

## Failure semantics

During the audits the local signer and a live service both rejected the same classes of bad requests: replayed headers, wrong receiver, tampered signature, stale or future nonce, method or path mismatch, modified body and missing headers. The local tests reproduce these (see `tests/security/test_signer.py`); the live 401 responses were recorded against Desearch's balance endpoint. Clients should treat any 401 as an authentication problem, not retry blindly: re-sign a fresh request instead.

## Limits

A successful signed balance call proves the signing key is accepted by that endpoint. It does not prove that paid endpoints on the same service work; no paid call has been made. Only the six balance endpoints in [services.md](services.md) were exercised.
