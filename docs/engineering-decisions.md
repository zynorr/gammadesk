# Engineering Decisions

Non-obvious decisions and why they exist. (Decisions that merely restate the architecture live
in `docs/architecture.md`.)

1. **SDK pinned exactly (`bittensor==11.3.16`).** The v11 surface (intents, plan/execute, reads
   catalog, `http_auth`, gamma namespace) is the protocol contract GammaDesk exercises. Official
   docs can describe later SDK additions; we verified every callable against the installed
   version (see docs/verification-summary.md; the full documentation audit lives in the private
   development archive) and refuse to silently upgrade.
2. **Registry is scanned dynamically — never cached-in as constants.** The 143-subnet / 32-service
   numbers are dated observations, not facts to hardcode. NetUID sets, names, manifest URLs and
   verification results are derived from chain on each discover; cached snapshots are always
   labelled with `scanned_at` and "NOT live".
3. **Manifest normalization is tolerant and classification-first.** Real manifests deviate
   (SN117 `pricing` is a list; SN25 omits balance/btauth; SN80/103/36 serve HTML; one subnet
   published a second publisher hotkey). A strict parser would crash on one subnet; the
   normalizer never raises and emits a verification class per record so the UI can be honest.
4. **Last-known-good fallback is a distinct class (`manifest_stale_cache`), not a silent reuse.**
   Serving cached manifest data without a label would violate the "cached is not live" rule;
   degrading to `unreachable` on a transient blip threw away good data. The stale class keeps the
   data usable while staying truthful, and the next refresh retries live.
5. **SSRF policy is strict and applied twice.** Registry fetch validates every hop; and because a
   manifest is untrusted input, service adapters revalidate manifest-declared URLs before
   attaching btauth/1 signatures — otherwise a malicious `balance_url` turns the CLI into a
   signed-request SSRF vector. NAT64 well-known prefix is unwrapped (WSL DNS64 otherwise flags
   public hosts as private); transient DNS failures are retried — but only for `dns_fail_*` issues,
   never for actual policy violations.
6. **Per-subnet adapters, not a "universal" request format.** The six services share a balance
   schema but differ in signing target (`?hotkey=` inside the signed path for SayGM/Engy/Hippius/
   Targon), catalog access (signed vs public), and paid-call shapes. A common base class holds
   request/ledger logic; each adapter owns its exact contract.
7. **`bt.Policy` is presented as a client-side guardrail everywhere.** It is enforced in the SDK
   executor before signing, not by the chain. The CLI help, plan panel and docs repeat this so no
   operator mistakes it for an on-chain limit.
8. **Financial execution is gated by a wallet-owner authorization file, not a CLI flag.** A flag
   or config key is too easy to enable accidentally; an exact-scope file (`action`, `netuid`,
   `hotkey`, amounts, cap, network) that must match the operation makes authorization explicit,
   auditable and fail-closed. The file is never auto-created.
9. **Ledger separates layers because the chain cannot give per-request attribution.**
   `gamma_spent` is an aggregate counter (netuid, service hotkey, hotkey). The ledger therefore
   keeps local receipts, service-reported costs, balance snapshots and chain funding events in
   separate tables, each with a verification label; reconciliation compares service-reported
   deltas and flags drift rather than inventing chain-level per-request proofs.
10. **No automatic retries on signed/paid requests.** Nonce-bearing signatures and potential
    charges make silent retries risky; the only retry in the codebase is the bounded DNS
    validation retry in the manifest fetcher (idempotent, read-only).
11. **QA toolchain choices.** Ruff uses a curated rule set (correctness + imports + safe
    modernizations) with documented ignores (`UP045` explicit pydantic Optional style; `BLE`
    excluded because CLI boundary handlers intentionally catch Exception and were audited by
    hand). Bandit runs with explicit `# nosec B110/B112` annotations where exceptions are
    deliberate isolation points. mypy/pyright were not adopted: the code is already typed at the
    data boundaries via pydantic, and the dynamic SDK surface would mostly generate noise.
12. **Test seams over mocks of the SDK.** The fetcher accepts an httpx `transport`, letting
    offline tests exercise the real redirect/oversize/304 logic. SDK interactions are tested
    against golden vectors and live read-only calls instead of fake `Subtensor` doubles, so a
    passing suite proves the real contract.

# Survey notes (rejected alternatives)

- **Generic single-table ledger**: rejected — it blurs funding vs consumption and would imply
  per-request chain accounting that does not exist.
- **Routing/failover proxy**: rejected in research (SayGM/Kitani/SOMA already route; different
  product).
- **Hardcoding service metadata (hotkeys/balance URLs)**: rejected — values come from the
  registry snapshot; constants remain only as fallbacks inside known adapters and are validated.

## Phase 3.6 decisions

13. **Connection-level IP pinning for outbound HTTP (DNS-rebinding closure).** Implemented
    `PinnedIPTransport` (`src/gammadesk/net.py`) rather than accepting the TOCTOU residual risk:
    resolve once → reject any private address → connect to the validated IP literal, keeping the
    original hostname as TLS SNI + certificate name (httpcore `sni_hostname` extension) and as
    the HTTP `Host` header. Rationale: preserves certificate validation, HTTPS-only, redirect
    revalidation (each hop re-pins), IPv4/IPv6/NAT64, timeouts; failed connects fall back only
    to other validated addresses; keep-alive pooling is disabled for these clients so a TLS
    session for one hostname is never reused for another hostname on the same IP. Verified with
    adversarial offline tests (rebinding flips, mixed answers, private literals, NAT64) and the
    live six-service balance suite.
14. **Reproducible builds via committed `uv.lock`.** `uv lock` pins the full graph (bittensor
    stays exactly 11.3.16). Clean-room install uses `uv export --no-dev` requirements plus the
    built wheel (`--no-deps`), never an editable install. Lockfile refreshes are intentional
    changes, not side effects of running tests.
15. **Root-anchored secret ignore patterns.** `.gitignore` uses `/wallet/`, `/wallets/`,
    `/coldkey*`, `/hotkey*`, `/mnemonic*`, `/secrets/` instead of global patterns, after a
    global `wallet/` pattern silently excluded the `src/gammadesk/wallet/` package from git and
    from wheel/sdist builds (caught by the Phase 3.6 clean-room install; the working tree had
    masked it). Any future ignore rule touching source-shaped names must be anchored and covered
    by the build-content check.

