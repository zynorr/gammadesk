# GammaDesk — Final Evidence Register (Phase 4 freeze)

Date of freeze: 2026-12-22 (UTC) · Repo commit at freeze: 734f5f1 · No financial operation executed.
This is the single source of truth for the demo, README and pitch. Nothing below is upgraded
without a fresh test; labels: LIVE VERIFIED · SOURCE VERIFIED · DRY-RUN VERIFIED · SIMULATED ·
DOCUMENTED · BLOCKED · UNVERIFIED.

## Service compatibility tiers (never combine these into one number)

| Tier | Count | Detail |
|---|---:|---|
| 1. Discovered services (on-chain `services` registry, block 9,775,155, 2026-12-22) | **32** | One entry per netuid across 143 subnets; names/URLs in cached snapshot & fixtures |
| 2. Manifests retrieved (HTTP 200) | **31 / 32** | 28 JSON bodies; 3 HTML pages (SN36, SN80, SN103); 1 host unreachable (SN110) |
| 3. Normalized service records | **32** | 27 `manifest_ok` · 1 `manifest_partial` · 3 `html_not_manifest` · 1 `unreachable` |
| 4. Publisher field-match verified | **28 / 28 JSON manifests** | manifest `publishers[].hotkey` == on-chain service hotkey (equality check, not a signature) |
| 5. Authentication-verified (btauth/1 signed balance → HTTP 200 + `signed_hotkey_echo`) | **6** | SN22 Desearch, SN64 Chutes, SN28 SayGM, SN53 Engy, SN75 Hippius, SN4 Targon |
| 6. Paid-service-tested (successful paid API response) | **0** | BLOCKED by design — paid calls await the authorized funded gate |

## Capability evidence (all re-confirmed 2026-12-22 unless noted)

| Capability | Method / result | Level | Evidence location | Proves | Does NOT prove | Current? |
|---|---|---|---|---|---|---|
| SDK integration | Installed `bittensor==11.3.16`; every call site matched to `inspect.signature` / reads catalog | SOURCE VERIFIED | private-dev-archive/bittensor-documentation-audit.md | Code targets the real installed API | Future SDK versions | Yes |
| Subnet discovery | `discover` live: 143 netuid reads, block 9,775,155 | LIVE VERIFIED | submission/demo-captures/terminal-session.txt; p37_journey.log | Dynamic chain reads | — | Yes |
| Service discovery | `services` registry scan → 32 entries | LIVE VERIFIED | same | Registry layer is real and scanned | 32 is a permanent count | Yes |
| Manifest retrieval | 31/32 fetched live; classification 27/1/3/1 | LIVE VERIFIED | p37_journey.log; test fixtures | Fetch + classify heterogeneous manifests | Provider content authenticity | Yes |
| Publisher comparison | 28/28 field equality | LIVE VERIFIED | fixtures + normalizer tests | Cross-check works | Cryptographic signing of manifest contents | Yes |
| SSRF protection + pinned IP transport | 15 pinned-transport tests, 9 fetcher tests, 45+ URL-safety cases (NAT64, redirects, oversize) | SOURCE/UNIT VERIFIED + live compatibility | tests/security/test_pinned_transport.py, tests/integration/test_fetcher.py | Private targets rejected; rebinding flip fails closed; SNI/Host preserved | 100% security proof | Yes |
| btauth/1 authentication | Golden vectors (sr25519 payload exact; Ed25519 pinned cross-impl); 6/6 live 200s; local+live negative matrices | LIVE VERIFIED | tests/security/test_signer.py; p37_journey.log | Requests signed per spec; servers accept; failures 401 | Paid endpoints behave identically | Yes |
| Service balances (6) | HTTP 200 + `signed_hotkey_echo` (Desearch 358ms–3.2s measured; Hippius rate-limits fresh hotkeys 429 edge) | LIVE VERIFIED | p37_journey.log; p36_live.log | Signed identity + USD balance read | Paid consumption | Yes |
| Gamma balances | oracle 166.3, `gamma_enabled` true, deposits none (SN22) | LIVE VERIFIED | terminal-session.txt; journey log | Chain gamma state readable | — | Yes |
| Gamma quote | 0.01 TAO → ~1.65 gamma live | LIVE VERIFIED | terminal-session.txt | Real quote path | Spending | Yes |
| Gamma planning | mint `--dry-run` (fee τ0.000663, effects, 5% guard, cap) + spend `--dry-run` violation (no deposit) | DRY-RUN VERIFIED | terminal-session.txt, terminal-session-2.txt | SDK `plan()` + policy + violations work | Execution | Yes |
| Execution gate refusal | `gamma mint` without `--dry-run` → exit 4, "No transaction was broadcast" | LIVE VERIFIED | p37_exits.log; terminal-session.txt | Gate fails closed from CLI | — | Yes |
| Gamma mint / spend execution | Not attempted | **BLOCKED** | runbook docs/gamma-payments.md (≤0.0107 TAO ≈ $1.78) | — | — | Awaiting authorization |
| Paid Desearch / Chutes calls | Previews only; live pricing catalog (25 models, USD) | **BLOCKED** (preview SOURCE/DOCUMENTED) | services/desearch.py, chutes.py; /gamma/models live | Pricing + request prep | A paid call succeeding | Awaiting authorization |
| Usage ledger | 13+ live receipts (signed_hotkey_echo rows), reconcile, CSV/JSON export | LIVE VERIFIED (local receipts) | terminal-session.txt; terminal-session-2.txt | Durable labelled records | Per-request chain attribution (does not exist) | Yes |
| On-chain reconciliation | `gamma_spent` aggregate read (0 for fresh hotkey); balance/deposit reads | LIVE VERIFIED (aggregate) | gamma reader; terminal-session.txt | Chain counters readable; model honest | Funded spend reconciliation | Yes |
| Web console | Playwright 58/58 checks ×4 viewports; hostile-XSS dataset; 25 screenshots | LIVE VERIFIED (browser) | private-dev-archive/browser-qa/; p36_browser_qa.log | Real exported data renders; hostile data safe | Live signing in browser (none by design) | Yes (re-ran 3.7) |
| Tests / quality | 92 offline + 13 live passed; 6/6 security mutations killed; ruff 0; bandit 0; pip-audit clean; coverage 64% | VERIFIED | p36/p37 logs | Behavior is tested and protections load-bearing | — | Yes |
| Packaging | uv.lock; sync --locked tests; wheel/sdist incl. wallet pkg; clean-room CLI exit 0 | VERIFIED (build) | p36_rebuild.log; private-dev-archive/phase-3.6-report.md | Reproducible install | PyPI publication (not done) | Yes |

## Demo implication

The demo may claim tiers 1–5 and the dry-run/gate/ledger/console evidence. It must NOT claim a
paid transaction, a service-side credit or a successful paid API call. The video states this
explicitly (intro card, captions, end card).
