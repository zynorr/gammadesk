# Engineering decisions

Non-obvious choices and the reasoning behind them. Routine structure is covered in
[architecture.md](../architecture.md).

1. **The SDK is pinned exactly (`bittensor==11.3.16`).** The v11 surface (intents, plan and
   execute, read helpers, `http_auth`, the gamma namespace) is the protocol contract GammaDesk
   uses. Official docs can describe later SDK additions, so every callable was checked against
   the installed version (see [verification-summary.md](verification-summary.md)) and the pin is
   not upgraded silently.
2. **The registry is scanned dynamically, never baked in as constants.** Earlier observations
   like 143 subnets and 32 services are dated facts, not values to hardcode. NetUID sets, names,
   manifest URLs and verification results come from the chain on every `discover`; cached
   snapshots carry `scanned_at` and a NOT live label.
3. **Manifest normalisation is tolerant and classifies before it parses.** Real manifests deviate:
   one subnet lists `pricing` as an array, another omits balance and btauth fields, three serve
   HTML, and one published a second publisher hotkey. A strict parser would fail on a single
   subnet, so the normaliser never raises and emits a verification class per record.
4. **Last-known-good fallback is its own class (`manifest_stale_cache`), not silent reuse.**
   Serving cached manifest data unlabelled would break the cached-is-not-live rule, while
   degrading to `unreachable` on a transient blip throws away good data. The stale class keeps
   the data usable, stays truthful, and the next refresh retries live.
5. **SSRF policy is strict and applied twice.** Registry fetches validate every hop, and because a
   manifest is untrusted input, service adapters validate manifest-declared URLs again before
   attaching btauth/1 signatures. Without that, a malicious `balance_url` would turn the CLI into
   a signed-request SSRF vector. The NAT64 well-known prefix is unwrapped because WSL DNS64
   otherwise reports public hosts as private. Transient DNS failures are retried, but only for
   `dns_fail` markers and never for policy violations.
6. **Per-subnet adapters instead of a universal request format.** The six services share a
   balance schema but differ in what the signature covers (`?hotkey=` is inside the signed path
   for SayGM, Engy, Hippius and Targon), in catalog access (signed versus public) and in paid-call
   shapes. A shared base class holds request and ledger logic; each adapter owns its contract.
7. **`bt.Policy` is described as a client-side guardrail everywhere.** The SDK executor enforces
   it before signing; the chain does not. CLI help, the plan panel and the docs repeat this so it
   is not mistaken for an on-chain limit.
8. **Financial execution is gated by a wallet-owner authorization file, not a CLI flag.** A flag
   or config key is easy to enable by accident. An exact-scope file (`action`, `netuid`, `hotkey`,
   amounts, cap, network) that must match the operation makes approval explicit and fail-closed.
   Nothing in the CLI creates the file.
9. **The ledger separates layers because the chain cannot attribute per request.** `gamma_spent`
   is an aggregate counter per (netuid, service hotkey, hotkey). Local receipts, service-reported
   costs, balance snapshots and chain funding events therefore live in separate tables with their
   own verification labels. Reconciliation compares service-reported deltas and flags drift
   rather than inventing per-request chain proofs.
10. **No automatic retries on signed or paid requests.** Nonce-bearing signatures and possible
    charges make silent retries risky. The only retry in the codebase is the bounded DNS
    validation retry in the manifest fetcher, which is read-only and idempotent.
11. **QA toolchain choices.** Ruff runs a curated rule set (correctness, imports, safe
    modernisations) with documented ignores: `UP045` for explicit pydantic Optional style, and
    `BLE` because CLI boundary handlers intentionally catch Exception and were reviewed by hand.
    Bandit runs with explicit `# nosec B110/B112` annotations where exceptions are deliberate
    isolation points. mypy and pyright were not adopted: the data boundaries are already typed
    with pydantic and the dynamic SDK surface mostly produces noise.
12. **Test seams instead of SDK mocks.** The fetcher accepts an httpx `transport`, so offline
    tests exercise the real redirect, oversize and 304 logic. SDK interactions are tested against
    golden vectors and live read-only calls instead of fake Subtensor doubles, so a passing suite
    proves the real contract.

## Rejected alternatives

- **Single-table ledger.** Rejected: it blurs funding against consumption and would imply
  per-request chain accounting that does not exist.
- **Routing or failover proxy.** Rejected during research. SayGM, Kitani and SOMA already route;
  that is a different product.
- **Hardcoding service metadata (hotkeys, balance URLs).** Rejected: values come from the
  registry snapshot. Constants remain only as validated fallbacks inside known adapters.

## Added during hardening

13. **Connection-level IP pinning for outbound HTTP.** `PinnedIPTransport` (`src/gammadesk/net.py`)
    was implemented instead of accepting the check-then-connect residual risk. It resolves once,
    rejects any private answer, and connects to the validated IP literal while keeping the
    hostname as TLS SNI, certificate name (httpcore's `sni_hostname` extension) and HTTP Host
    header. Certificate validation, HTTPS-only, redirect revalidation (each hop re-pins),
    IPv4/IPv6/NAT64 and timeouts are preserved. Failed connects fall back only to other validated
    addresses, and keep-alive pooling is disabled for these clients so a TLS session for one
    hostname is not reused for another hostname on the same IP. Covered by adversarial offline
    tests (rebinding flips, mixed answers, private literals, NAT64) and the live six-service
    balance suite.
14. **Reproducible builds via a committed `uv.lock`.** `uv lock` pins the full graph and bittensor
    stays at 11.3.16. The clean-room install uses `uv export --no-dev` requirements plus the built
    wheel with `--no-deps`, never an editable install. Lockfile refreshes are intentional changes,
    not side effects of running tests.
15. **Root-anchored secret ignore patterns.** `.gitignore` uses `/wallet/`, `/wallets/`,
    `/coldkey*`, `/hotkey*`, `/mnemonic*` and `/secrets/` instead of global patterns. A global
    `wallet/` pattern had silently excluded `src/gammadesk/wallet/` from git and from wheel and
    sdist builds; the Phase 3.6 clean-room install caught it because the working tree masked it.
    Any future ignore rule matching a source-shaped name must be anchored and covered by the
    build-content check.
