# Security model & review

GammaDesk is a local developer tool that touches two sensitive surfaces: a wallet
(signing only) and untrusted external manifests. This document states the threats and
the implemented protections. No real funds were used to test any scenario.

## Wallet safety

- **No key material handling by GammaDesk.** Keys are loaded only by the official Bittensor
  SDK from `~/.bittensor/wallets`. GammaDesk reads wallet/hotkey *names* and public SS58
  addresses; it never prints, stores, copies or transmits seeds/privates.
- **Local signing only.** btauth/1 headers are produced with `bt.http_auth.sign` on this
  machine; only the headers go over the network.
- **Log redaction.** A logging filter scrubs signatures, `Authorization`/API-key headers,
  `sk-…` tokens and long hex strings. `log_safe_headers()` renders truncated signatures.
- **No server-side custody.** There is no backend that holds keys.
- If a hotkey file is password-protected, set `BT_WALLET_PASSWORD` (SDK-supported) or sign
  interactively; never paste secrets into the repo. `.gitignore` blocks wallet dirs, `.env`
  and key files.

## API security (btauth/1)

Validated in Phase 2 and re-tested here (offline golden vectors + live negative matrix):

| Case | Result |
|---|---|
| valid signature | 200, server echoes the signing hotkey |
| replayed headers | 401 `replayed_request` |
| wrong receiver | 401 `wrong_receiver` |
| tampered signature / method / path / body mismatch | 401 `bad_signature` |
| stale nonce (10 s window) / future nonce (2 s skew) | 401 `stale_request` |
| missing header | 401 / `MalformedAuth` (local) |
| unsigned request | 401 Unauthorized |

- Nonce: fresh `time.time_ns()` per request; headers are never reused.
- Path rules differ per service: SayGM/Engy/Hippius/Targon require `?hotkey=` **inside the
  signed path**; Desearch/Chutes sign the bare path. Adapters encode this.
- The canonical payload (version/scheme/method/path+query/sha256(body)/nonce/sender/receiver)
  matches the official docs golden vectors byte-for-byte (sr25519) and the pinned Ed25519
  signature verifies cross-implementation.

## Manifest / SSRF protections

Service manifests are untrusted input fetched from URLs published on-chain.

- HTTPS only; **no silent downgrade** to HTTP.
- Every URL (initial + each redirect hop) is DNS-resolved and rejected if it maps to a
  private, loopback, link-local, multicast, reserved or unspecified address; URL userinfo
  is rejected; redirects capped at 3. NAT64 well-known prefix (`64:ff9b::/96`, returned by
  DNS64 networks such as WSL's) is unwrapped to its embedded IPv4 for the check; the RFC 8215
  local-use prefix `64:ff9b:1::/48` remains rejected. Transient DNS lookup failures are retried
  up to 3 times, but only when the *only* issue is a `dns_fail_*` marker.
- Response body capped at 1 MB with a 10 s timeout; JSON detection is content-sniffed.
- Malformed/hostile bodies are classified (`html_not_manifest`, `unparseable_not_json`,
  `json_not_object`, …) and never crash the scanner. A failed refresh with a cached 200 body
  falls back to the cached body labelled `manifest_stale_cache` (never presented as fresh).
- **Manifest-declared URLs are re-validated before any signed request.** `services/base.py`
  runs the same URL-safety policy on `balance_url` (and other manifest endpoints) before
  attaching btauth/1 headers; an unsafe destination raises `SecurityViolation` (exit 5).
  Without this, a malicious manifest could point `balance_url` at localhost/private hosts
  and collect signed requests.
- Publisher integrity: each manifest's `publishers[].hotkey` **field** is compared for
  equality with the on-chain `services` hotkey for that netuid (28/28 matched at audit time).
  This is a text-field cross-check, **not** a cryptographic signature over manifest contents;
  the console/CLI label it "publisher on-chain match" with that meaning.
- No dynamic code execution, no endpoint crawling beyond the manifest URLs themselves.

### DNS rebinding — connection-level protection (implemented in Phase 3.6)

`PinnedIPTransport` (`src/gammadesk/net.py`) closes the validate-then-connect TOCTOU:
it resolves the hostname once, rejects if any returned address is private, connects to
the validated IP literal, and keeps the real hostname for TLS (httpcore `sni_hostname`
→ SNI + certificate hostname verification) and for the HTTP `Host` header. Every request
— including each redirect hop, which the fetcher re-validates — is resolved and pinned
independently, so a rebinding answer on a later request fails closed. Failed connects fall
back only to the *other validated* addresses. Keep-alive pooling is disabled for these
clients so a TLS session for one hostname is never reused for another hostname on the
same IP. Adversarial tests cover public→private flips between requests, mixed answers,
private literals, NAT64 pinning, and the actual dispatch target.
Residual trust: the resolver itself is trusted (a compromised resolver returns what it is
told, as with every DNS-based client); an on-path attacker cannot change the pinned
destination between validation and connect.

## Transaction reliability & financial gate

- Planning uses the official SDK `sub.plan(intent, wallet)` → `PlanPreview` with fee, effects,
  warnings, violations; every plan is labelled **`NOT EXECUTED - DRY RUN`**.
- **`bt.Policy` is a client-side SDK guardrail** enforced in `bittensor/executor.py` before
  signing — it is *not* an on-chain covenant. This is stated in `--help`, `plan_panel` and docs.
- Broadcasting requires a separate wallet-owner file `~/.gammadesk/authorization.json` whose
  `scope` matches the exact operation (action, netuid, hotkey/service hotkey, amounts, cap,
  network). Absent file → `FinancialAuthorizationRequired` (exit 4). CLI flags cannot bypass it.
- Input validation: SS58 checksum verification, netuid range, positive decimals, gamma spend
  minimum 0.1, service-hotkey equality with the on-chain registry entry, deposit-required check
  (plan violation when absent). Duplicate-submission protection: one pending spend per subnet is
  a chain rule; GammaDesk never retries financial operations.
- Paid API calls (Desearch search, Chutes chat) are not implemented as executable requests in
  this build: they raise `FinancialAuthorizationRequired` with documented request previews.

## Application reliability

- All network calls have timeouts. Retries are minimal and bounded: the manifest fetcher
  retries only DNS validation lookups (≤3 attempts, transient `dns_fail_*` only); signed and
  paid HTTP requests are never retried automatically.
- Manifests/snapshots cached with `last_checked`/`scanned_at`; offline mode never labels cached
  data as live.
- Ledger inserts are idempotent (`INSERT OR IGNORE`, UUID PK); reconciliation flags drift
  between service-reported costs and balance deltas.
- Service downtime (e.g., the unreachable SN110 manifest in the audit) degrades to a classified
  record, not a crash.

## Known residual risks

- DNS resolver trust: connection-level pinning (Phase 3.6) removes the validate-then-connect
  window, but the resolver's own answer is still trusted, as with any DNS-based client.
- Service balance endpoints are authoritative per service; GammaDesk cannot verify their
  accounting independently.
- A malicious but well-formed manifest could advertise misleading prices; GammaDesk shows the
  manifest source and publisher match so users can judge.
- The host clock must be sane (btauth nonce window); remediation messages explain stale/future
  nonce rejections.
