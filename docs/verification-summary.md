# Verification Summary

Concise, dated record of GammaDesk's automated verification and independent audits. Full
reports (code review, security audit, Phase 3.6/3.7 reports, product review, the complete
25-screenshot browser QA set, and the development log) are retained in the project's private
development archive.

All results below were produced against the published commit tree, live Bittensor mainnet
(finney) and real subnet services on 2026-12-21/22 UTC. **No financial transaction or paid API
call was executed** — that boundary is deliberate and labelled throughout.

## Automated suites

| Suite | Command | Result |
|---|---|---|
| Offline (unit + integration + security) | `pytest -q` | 92 passed, 1 skipped, 1 deselected |
| Live (read-only, zero funds) | `RUN_LIVE=1 pytest -m live` | 13 passed |
| Browser QA (Chromium/Playwright, 4 viewports) | scripted 58 checks | 58/58 passed, 0 console/page errors |
| Coverage (offline) | `pytest --cov=gammadesk` | 64% (network-heavy modules exercised live) |
| Lint | `ruff check src tests` | 0 errors |
| Security lint | `bandit -q -r src` | 0 issues |
| Dependency audit | `pip-audit` | no known vulnerabilities |
| Packaging | `uv build` + clean-room install | wheel & sdist verified; clean CLI exits 0 |

## Key security hardening (each covered by regression tests)

- Signed-request SSRF guard: manifest-declared URLs re-validated before any signed request.
- Connection-level IP pinning (`PinnedIPTransport`): resolve→validate→connect to pinned IP with
  TLS SNI/certificate name + Host preserved; public→private rebinding flips fail closed.
  Residual trust: the DNS resolver itself (documented in docs/security.md).
- Hardened manifest fetching: HTTPS-only, per-hop revalidation, NAT64-aware private-IP rejection,
  1 MB cap, 10 s timeout, ≤3 redirects, transient-DNS retry only, stale-cache fallback labelled.
- Financial execution gate: exact-scope wallet-owner authorization file required; CLI exits 4
  otherwise; `bt.Policy` documented as client-side only.
- Untrusted input rendered safely: Rich escaping in the CLI, escaped values in the console
  (hostile-XSS dataset verified literal rendering, zero injected elements).
- Mutation checks: disabling each of the six protections makes targeted tests fail (all killed).

## Evidence highlights (live, zero funds)

- 32 on-chain service entries discovered (block 9,775,155, 2026-12-22); 31/32 manifests fetched
  (27 `manifest_ok`, 1 partial, 3 HTML, 1 unreachable); 28/28 JSON publisher fields matched.
- 6/6 btauth/1 signed balance reads: HTTP 200 with `signed_hotkey_echo` (SN22, 64, 28, 53, 75, 4).
- Live gamma quote; mint/spend dry-run plans with fees, effects and policy; gate refusal exit 4;
  ledger with verification levels, reconciliation and exports.
- Tier honesty: 32 discovered ≠ 32 integrated; 6 auth+balance tested; 0 paid-service tested.

Selected screenshots: `docs/screenshots/`. Full evidence matrix: `submission/final-evidence-register.md`.
