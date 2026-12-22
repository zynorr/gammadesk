# Documentation accuracy report

Review pass: 2026-12-22 (UTC). Scope: README.md, CONTRIBUTING.md, SECURITY.md, CHANGELOG.md
and every file under docs/. Method: each factual claim was traced to source, a test, the installed
SDK (bittensor 11.3.16), the captured CLI help output, or the recorded live evidence of
2026-12-21/22. Anything that could not be traced was reworded or removed.

## Claims checked against code or evidence

| Claim | Where | Verified against | Result |
|---|---|---|---|
| CLI command names, arguments and options | docs/cli-reference.md, README quickstart | `--help` output of every command and subcommand (see link-and-command-verification.md) | Match |
| Exit code 4 from the financial gate, code 5 for unsafe URL, code 2 for missing wallet, code 3 for DNS | docs/cli-reference.md, docs/troubleshooting.md, docs/security.md | `utils/errors.py`, `wallet/safety.py`, `services/base.py`, unit tests | Match |
| Authorization file schema (`approved_by`, `scope` keys, exact string match, never created by the CLI) | docs/configuration.md, docs/gamma-payments.md | `wallet/safety.py` docstrings and comparison loop | Match |
| State paths (`config.json`, `cache/registry.json`, `cache/normalized.json`, `cache/manifests/`, `ledger.db`, `authorization.json`) | docs/configuration.md | `config.py` layout and cache module | Match |
| Env vars and precedence (`GAMMADESK_HOME`, `BT_NETWORK` over config over finney, `BT_WALLET_PASSWORD`, `BT_WALLET_PATH`, `GAMMADESK_LOG_LEVEL`) | docs/configuration.md | `config.py` (selected_network), logging, wallet listing | Match |
| Cache windows (registry 1 h, manifests 6 h with ETag/Last-Modified, `manifest_stale_cache` fallback) | docs/configuration.md, docs/services.md, docs/security.md | `scanner.py`, `fetcher.py`, `cache.py` | Match |
| 0.1 gamma minimum spend, 10 s nonce window with 2 s future skew, pending spend limit | docs/gamma-payments.md, docs/authentication.md, docs/troubleshooting.md | Official Gamma and signed-request guides plus installed SDK constants and Phase 2 tests | Match |
| Fetcher limits (HTTPS only, 3 redirects, 1 MB cap, 10 s timeout, DNS retry only on dns_fail) | docs/security.md, docs/services.md | `registry/fetcher.py`, `net.py`, security tests | Match |
| Pinned transport behaviour (resolve once, reject private, SNI/Host preserved, redirects re-pinned, no keep-alive) | docs/security.md, docs/architecture.md | `net.py`, `tests/security/test_pinned_transport.py` | Match |
| Six adapters and the signed-path differences (`?hotkey=` for SayGM/Engy/Hippius/Targon) | docs/services.md, docs/architecture.md | `services/*.py`, live balance suite | Match |
| Verification labels (`signed_hotkey_echo`, `http_observation`) | docs/ledger.md, docs/services.md | `ledger/models.py`, adapter base, reconciliation | Match |
| Test counts (92 offline, 13 live) and coverage (64 percent) | docs/development/testing.md, docs/engineering/verification-summary.md | Recorded run of the offline and live suites on 2026-12-22 | Match, dated |
| No Gamma mint, no Gamma spend, no paid call | README, docs/limitations.md, docs/gamma-payments.md | Ledger contents and the whole audit trail | Stated everywhere |

## Corrections made during the rewrite

- Removed every reference to `docs/quickstart.md`, `docs/engineering-decisions.md` and
  `docs/verification-summary.md` at their old paths. Those pages now live at
  docs/getting-started.md, docs/engineering/decisions.md and
  docs/engineering/verification-summary.md.
- Screenshots moved from `docs/screenshots/` to `docs/assets/`; the README dropped its image
  embeds in a later pass, so the files now serve the docs and the submission archive only.
- Removed em dashes and en dashes across the public docs and rewrote the affected sentences.
- Replaced absolute statements about the registry size (for example "32 services") with dated
  observations and a pointer to the dynamic scan.
- Reworded the install section: the tested path is `uv sync --locked` inside WSL2 or Linux with
  Python 3.14.4; `uv tool install gammadesk` is documented only as the local-path install
  (`uv tool install .`), because there is no PyPI release.
- Fixed the description of the live suite: it does not test model pricing for every service, only
  the catalogs that expose pricing (Chutes and SayGM were checked).
- Dropped the earlier claim that all 32 registry entries could be "consumed"; discovery, manifest
  retrieval, normalisation, authentication and balance verification are now separate rows in the
  services table.

## Deliberately left out

The public docs do not link to `submission/` internals beyond the demo video and the evidence
register, and they do not quote the private audit reports (code review, security audit, Phase 3.6
and 3.7 reports). Those stay in the development archive. The verification summary in
docs/engineering/ carries the same numbers without the narration.
