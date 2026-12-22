# Verification summary

Dated record of GammaDesk's automated verification and independent audits. The longer reports
(code review, security audit, hardening and product reviews, the full browser QA set and the
development log) are kept in a private development archive and are not part of the public tree.

Everything below was produced against the published commit tree, live Bittensor mainnet (finney)
and real subnet services on 2026-12-21 and 2026-12-22 UTC. No financial transaction and no paid
API call was executed. That boundary is deliberate and labelled throughout.

## Automated suites

| Suite | Command | Result |
|---|---|---|
| Offline (unit, integration, security) | `pytest -q` | 92 passed, 1 skipped, 1 deselected |
| Live (read-only, zero funds) | `RUN_LIVE=1 pytest -m live` | 13 passed |
| Browser QA (Chromium, 4 viewports) | scripted 58 checks | 58/58 passed, 0 console or page errors |
| Coverage (offline) | `pytest --cov=gammadesk` | 64 percent; network-heavy modules are exercised by the live suite |
| Lint | `ruff check src tests` | 0 errors |
| Security lint | `bandit -q -r src` | 0 issues |
| Dependency audit | `pip-audit` | no known vulnerabilities |
| Packaging | `uv build` plus clean-room install | wheel and sdist verified, clean CLI exits 0 |

## Security hardening (each item covered by regression tests)

- Signed-request SSRF guard: manifest-declared URLs are validated again before any signed request.
- Connection-level IP pinning (`PinnedIPTransport`): resolve, validate, connect to the pinned IP
  with TLS SNI, certificate name and Host preserved; public to private rebinding flips fail
  closed. Residual trust in the DNS resolver is documented in [security.md](../security.md).
- Hardened manifest fetching: HTTPS only, per-hop revalidation, NAT64-aware private-IP rejection,
  1 MB cap, 10 second timeout, at most 3 redirects, transient DNS retry only, labelled stale-cache
  fallback.
- Financial execution gate: exact-scope wallet-owner authorization file required, CLI exits 4
  otherwise; `bt.Policy` documented as client-side only.
- Untrusted input rendered safely: Rich escaping in the CLI and escaped values in the console. A
  hostile XSS dataset rendered as literal text with zero injected elements.
- Mutation checks: disabling each of six protections made the targeted tests fail.

## Live evidence (zero funds)

- 32 on-chain service entries discovered at block 9,775,155 on 2026-12-22. 31 of 32 manifests
  fetched: 27 `manifest_ok`, 1 partial, 3 HTML, 1 unreachable. All 28 JSON publisher fields
  matched their on-chain service hotkey.
- 6 of 6 btauth/1 signed balance reads returned HTTP 200 with `signed_hotkey_echo`: Desearch (22),
  Chutes (64), SayGM (28), Engy (53), Hippius (75), Targon (4).
- Live gamma quote; mint and spend dry-run plans with fees, effects and policy; gate refusal with
  exit code 4; ledger with verification levels, reconciliation and exports.

Coverage tiers, to keep the numbers honest: 32 services were discovered, not 32 integrated; 6 had
both authentication and balance verified; 0 had a paid call tested. Screenshots used in the docs
live in `docs/assets/`.
