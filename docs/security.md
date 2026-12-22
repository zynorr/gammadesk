# Security

GammaDesk touches two sensitive surfaces: a wallet (signing only) and untrusted remote manifests. This page lists the protections that exist, how they are tested, and what they do not cover.

## Wallet safety

- Keys are loaded only by the Bittensor SDK from `~/.bittensor/wallets`. GammaDesk reads wallet and hotkey names and public SS58 addresses; it never prints, stores, copies or transmits seeds or private keys.
- btauth/1 headers are produced locally with `bt.http_auth.sign`; only the headers leave the machine.
- Logs pass through a redaction filter that scrubs signature and credential-shaped strings. `wallet/signer.py` also offers a truncated header view for verbose output.
- `.env` files, wallet directories, `authorization.json` and `ledger.db` are gitignored. Secret ignore patterns are root-anchored so they cannot match `src/gammadesk/wallet/` (a global `wallet/` pattern once excluded the wallet package from builds; the fix is covered by the build checks in the audit history).

## Manifest fetching

Manifests are untrusted input from URLs published on chain. `registry/fetcher.py` enforces:

- HTTPS only; no silent downgrade.
- DNS resolution checked at the start of the request and again at every redirect hop. Private, loopback, link-local, multicast, reserved and unspecified addresses are rejected. The RFC 6052 well-known NAT64 prefix (64:ff9b::/96, seen on DNS64 networks such as WSL) is unwrapped to its embedded IPv4 before the check; the local-use prefix 64:ff9b:1::/48 stays rejected.
- At most three redirects, a 1 MB body cap applied to the decoded stream, a 10 second timeout, and no userinfo in URLs.
- Transient DNS lookup failures are retried up to three times, but only when the sole issue is a `dns_fail` marker. Any security finding fails immediately.
- A failed refresh with a cached 200 body falls back to the cached body labelled `manifest_stale_cache`, never presented as fresh.

Bad bodies are classified (`html_not_manifest`, `unparseable_not_json`, `json_not_object`, `rejected_oversize`, `unreachable`) and never raise during scans.

## Connection-level IP pinning

URL validation alone is check-then-use: httpx would resolve the hostname again at connect time. `net.py` closes that window with `PinnedIPTransport`:

- Resolve once per request; reject if any returned address is private; connect to the validated IP literal.
- Keep the real hostname as TLS SNI and certificate name (httpcore's `sni_hostname` extension) and as the HTTP Host header, so certificate verification is unchanged.
- Every request and every redirect hop is pinned independently. A public-to-private flip between requests fails closed.
- Connect failures fall back only to the other validated addresses. Keep-alive pooling is disabled for these clients so a TLS session for one hostname is not reused for another hostname on the same IP.

Residual assumption: the resolver itself is trusted. Pinning removes the time-of-check window; it cannot make a malicious resolver honest. HTTPS with certificate validation still applies.

## Signed-request safety

- btauth/1 signs method, exact path with query, body hash, nonce, sender and receiver. Nonces are fresh per request; servers accept them once within a 10 second window (2 seconds future skew allowed).
- Service adapters re-validate manifest-declared URLs (`ensure_safe_service_url`) before attaching signed headers. A non-HTTPS or private destination raises a security error (exit code 5) instead of sending credentials. DNS-only failures there raise a network error (exit code 3).
- No automatic retries are made on signed or potentially charged requests. The only retry in the codebase is the bounded DNS validation retry in the fetcher.

## Untrusted text on screen

- The CLI escapes every manifest-derived or service-derived string before it enters Rich markup (tables, panels, plan previews), so a hostile manifest cannot restyle output or crash rendering.
- The console escapes every dynamic value before insertion into HTML; no link or image is generated from manifest URLs. A hostile-manifest dataset (script, img/onerror, svg/onload, javascript: URLs, tag markup in every field) was driven through the console in Chromium during QA: payloads rendered as literal text with zero injected elements and no dialogs.

## Financial gate

- Execution requires `~/.gammadesk/authorization.json` with an `approved_by` field and a `scope` whose every key matches the attempted operation as an exact string. Missing file or any mismatch refuses with exit code 4 before signing.
- `bt.Policy` (spend and fee caps, allowed NetUIDs) is enforced by the SDK executor on this machine. It is a client-side guardrail, not an on-chain limit, and every plan prints that reminder.
- No automatic resubmission of financial operations exists.

## Ledger and data

- All SQL statements are parameterized; the one dynamic SELECT is built from a constant column list.
- Ledger inserts are idempotent on a UUID primary key. Reconciliation uses Decimal arithmetic.
- Signatures are never stored. Balance snapshots hold service-reported values and the account hotkey, all public data.

## Known residual risks

- The DNS resolver is trusted (see above).
- Balance endpoints are service-authoritative; GammaDesk cannot verify their accounting.
- A well-formed manifest could misdescribe prices; the manifest URL, publisher match and verification class are shown so a reader can judge.
- Signed GETs are not retried; transient network failures surface as errors with remediation text.
- The funded execution path is delivered but unreachable without wallet-owner authorization; its live correctness is verified only up to the pre-broadcast boundary.
- The console is a static export; it trusts the locally produced `data.js`.
