# Judge Questions & Answers (with evidence pointers)

Every answer points to source, tests or live-capture evidence. Nothing relies on unexecuted
financial claims. Related: submission/final-evidence-register.md.

**1. Why is GammaDesk needed when btcli exists?**
btcli is the chain CLI and stays that way: we measured `btcli query services --netuid 22` → one
raw hotkey+URL per call (~4.9 s); discovering all 143 netuids means 143 invocations or a custom
loop. btcli has no manifest layer, no signed per-service balance reads, no model/pricing view,
no ledger. GammaDesk is the consumer workbench around the same SDK; where btcli is stronger
(full gamma chain suite) GammaDesk deliberately defers to it (docs/gamma-payments.md).

**2. What does GammaDesk do that a developer cannot easily do today?**
One command builds a classified catalog of all on-chain services (32 at block 9,775,155; 27
manifest_ok / 1 partial / 3 html / 1 unreachable) with publisher cross-checks; one command makes
a btauth/1-signed balance request to any of six live subnets (HTTP 200 + signed_hotkey_echo);
one command produces SDK dry-run gamma plans under policy; a ledger records everything with
verification levels.

**3. Why Python?**
The official Bittensor SDK is Python-first (v11 we use ships the `bittensor` package + btcli).
The whole ecosystem's examples, intents and `bt.http_auth` live there; nothing is re-implemented
outside the SDK.

**4. How does service discovery work?**
`registry/scanner.py`: enumerate subnets (`subnets.all()` → 143), read `services` per netuid
(concurrent async reads via the async Subtensor client; sync fallback), collect entries
(hotkey + manifest URL), fetch manifests with the hardened fetcher, normalise, cache. Snapshot
and manifest timestamps are always shown; `--offline` is explicitly labelled not live.

**5. How do you know a manifest belongs to the correct subnet service?**
We compare the manifest's `publishers[].hotkey` **field** to the on-chain `services` hotkey for
that netuid — 28/28 JSON manifests matched at audit. This is an equality cross-check, NOT a
cryptographic signature over manifest contents, and our docs/console say exactly that
(docs/security.md).

**6. How does btauth/1 work?**
`bt.http_auth.sign` produces the five `X-Bittensor-*` headers from the canonical payload:
version, scheme, uppercase method, path+query, sha256(body), nonce_ns, sender, receiver. Nonce
window 10 s past / 2 s future, accepted once; receiver binding means a captured header is useless
elsewhere. We match the docs' golden vectors exactly (sr25519 payload; pinned Ed25519 signature
cross-verified) and our tests cover 8 local negative cases — live servers returned the same 401
semantics (verified in Phase 2/3 recorded runs).

**7. Why does each service need an adapter?**
The six services share a balance schema but differ operationally: saygm/engy/hippius/targon
require `?hotkey=` INSIDE the signed path; chutes' model catalog is a signed endpoint while
saygm/engy are public; paid-call shapes differ. One `BaseServiceAdapter` (signing, HTTP,
ledger, URL safety) + small per-service subclasses is the smallest honest abstraction.

**8. How are Gamma payments handled?**
Reads (`gamma_deposit`, `gamma_spent`, `gamma_balances`, `gamma_deposits`, `tao_usd_price`,
`gamma_enabled`) via the reads catalog; quotes via `sub.gamma.quote_mint_gamma`; plans via the
SDK's `plan()` on `bt.MintGamma`/`bt.SpendGamma` intents under `bt.Policy(max_spend_tao,
allowed_netuids)`; spend planning requires the service hotkey to equal the registry entry.
Everything printed is `NOT EXECUTED - DRY RUN`.

**9. Why are payments not enabled in the current demo?**
Safety and honesty: broadcasting requires the wallet owner's exact-scope authorization file
(`~/.gammadesk/authorization.json`); the CLI never creates it and exits 4 without it (verified
live). The micro-payment runbook (≈ 0.0107 TAO ≈ $1.78) is ready in docs/gamma-payments.md and
awaits owner authorization. We did not fake a paid step.

**10. What exactly does the ledger prove?**
It records LOCAL receipts: what GammaDesk sent, when, HTTP status, latency, service-reported
cost when present, payment status, and a verification level (e.g. `signed_hotkey_echo`). It also
stores service balance snapshots and separately any chain funding events we submit. It is not a
per-request on-chain receipt and the CLI/console print that note.

**11. Why can't `gamma_spent` be attributed to individual requests?**
The chain key is (netuid, service_hotkey, hotkey) — an aggregate counter. There is no per-request
attribution to read. Our accounting model splits funding (chain) from consumption (service
reported) and reconciles balance deltas vs reported costs, flagging drift
(ledger/reconciliation.py).

**12. How do you protect against malicious manifests?**
Hardened fetcher: HTTPS-only, DNS/private-IP rejection per hop (NAT64-aware), redirect
re-validation, 1 MB cap, 10 s timeout, ≤3 hops; malformed bodies become classified records,
never crashes; adapter clients re-validate manifest-declared URLs before attaching signed
headers (SecurityViolation exit 5); Rich output escapes all manifest strings; the console
escapes every dynamic value — hostile-XSS dataset verified literal rendering with zero injected
elements (browser QA).

**13. How do you prevent DNS rebinding?**
`PinnedIPTransport` (src/gammadesk/net.py): resolve once → reject private → connect to the
validated IP literal while the hostname remains TLS SNI/certificate name (httpcore
`sni_hostname`) and Host header; every request and redirect hop re-resolves/re-pins; a
public→private flip on the next request fails closed (adversarial tests); pooled keep-alive is
disabled to avoid cross-host TLS reuse. Residual trust: the resolver itself (documented).

**14. What happens when a subnet service becomes unavailable?**
Manifest failures are classified (`unreachable`, `html_not_manifest`, …); a failed refresh with a
cached 200 body falls back to the last-known-good copy labelled `manifest_stale_cache`; offline
mode serves the dated snapshot clearly marked not live; balance calls surface the HTTP error
with remediation (exit 3).

**15. What happens when Bittensor changes its SDK?**
We pin `bittensor==11.3.16` and commit `uv.lock`; every call site was matched to installed
signatures/catalog (private-dev-archive/bittensor-documentation-audit.md); upgrades are deliberate,
followed by the 92 offline + 13 live suites and the golden-vector tests.

**16. How many services are fully tested?**
Tiers, never merged: 32 discovered · 31/32 manifests retrieved · 27 classified manifest_ok ·
28/28 publisher fields matched · **6 authentication+balance tested (200 + hotkey echo)** ·
**0 paid-service tested** (blocked). See submission/final-evidence-register.md.

**17. How does GammaDesk benefit subnet operators?**
Their on-chain manifest/registry entry becomes discoverable and consumable from one client; the
catalog surfaces their endpoints, auth and pricing; consumption lowers their barrier to paying
users. No operator has endorsed or partnered with us (none claimed).

**18. What would adoption look like after the hackathon?**
Open-source release (GitHub + PyPI), quickstart-first onboarding, adapter recipe and additional
adapters, presence in Bittensor developer channels, then the authorized funded-gate demo. First
users: agent builders and multi-service teams who currently script per-provider integrations.

**19. What are the limitations?**
Paid execution unexecuted (authorization gate); six executable adapters of 32 discoverable
services; static console needs re-export after new usage; Hippius rate-limits brand-new hotkeys
(429); Linux/WSL only (SDK constraint); resolver trust remains after pinning; no browser signing
(by design).

**20. What would you build next?**
(1) Execute the authorized micro-payment gate (mint → credit → paid Desearch call) and enable
paid-call adapters behind it; (2) two more adapters from the registry with tests; (3) an
"add an adapter" guide; (4) optional hosted team console with budgets/exports; (5) DNS-over-HTTPS
resolver option.
