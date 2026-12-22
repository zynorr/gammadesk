# Codebase polish report

Date: 2026-12-22 (UTC). Branch `polish/codebase-refinement`, cut from `main` at `5751ee6`.
All work is uncommitted-adjacent: the single change commit is `Refine core implementation and
improve maintainability` followed by this document and the changelog in the same commit.

## 1. Initial baseline

Recorded in [polish-baseline.md](polish-baseline.md): offline suite 92 passed / 1 skipped /
1 deselected in 7.49 s; coverage 64% (2241 statements, 806 missed); ruff and bandit clean;
pip-audit clean; wheel and sdist built. Live suite: 12 passed, 1 failed (`saygm` balance, transient; the same test passed 1/1 on re-run).

## 2. Modules reviewed

Every Python module was read line by line: `net.py`; `config.py`; `__init__.py`, `__main__.py`,
`main.py`; `utils/{errors,logging,validation}`; `registry/{scanner,fetcher,normalizer,models,cache,
security}`; `services/{base,registry,desearch,chutes,saygm,engy,hippius,targon}`;
`wallet/{manager,identity,signer,safety}`; `gamma/{models,reader,quotes,policy,planner,executor}`;
`ledger/{database,models,recorder,reconciliation,export}`; `cli/{commands,common,formatting,
cmd_core,cmd_registry,cmd_services,cmd_ledger,cmd_wallet,cmd_gamma,cmd_gamma_extra,cmd_gamma_tx,
console_export}`. `web/console/{index.html,app.js,app_part2.js}` were re-read for unsafe
interpolation and dead code; all string fields go through `esc()`, numeric fields do not need it.
The JavaScript needed no change.

## 3. Problems identified

The findings register is the table in [polish-baseline.md](polish-baseline.md) (H-1, M-1..M-7,
L-1..L-9). One extra documentation defect surfaced while running the documented commands
(section 4, M-8).

## 4. Changes implemented

### H-1: execution path did not bind `bt.Policy`

`gamma/executor.py::_execute` opened `bt.Subtensor(network)` without a policy, so the plan-time
guardrail (spend cap, allowed NetUIDs) was not re-checked before signing; the docs and CLI text
claimed the SDK executor enforced it. Now `execute_mint` builds
`build_policy(max_spend_tao=amount_tao, allowed_netuids=[netuid])` (the planner's default cap is
`amount_tao`), `execute_spend` builds `build_policy(allowed_netuids=[netuid])`, and `_execute`
opens `bt.Subtensor(network, policy=policy)`. The authorization gate is still checked first,
before any SDK client exists. Regression test:
`test_executor_binds_policy_after_authorization` (authorization file in a temp `GAMMADESK_HOME`,
`_execute` intercepted, no network).

### M-1: reconciliation note literal

Removed the misspelled `"Chiain"` literal and its `.replace(...)`; the `NOTE` string is now the
intended text directly. Output unchanged.

### M-2: duplicate HTTP + ledger logic in `services/base.py`

`_signed_get` and `_public_get` each carried their own httpx call, JSON fallback, latency timing,
ledger write and error mapping. They now share `_http_get(url, headers=...)` (returns status, data,
latency, error) and `_record_call(...)` (ledger row). Both public-to-callers methods keep their
signatures and exact behaviour: same ledger fields, same `signed_hotkey_echo` detection, same
401/402 notes.

### M-3: dev extras did not match the documented commands

`pyproject.toml` `dev` extra now adds `pytest-cov`, `ruff`, `bandit`, `pip-audit`; `uv.lock`
regenerated (bittensor remains exactly 11.3.16). `uv run pytest`, `uv run pytest --cov=gammadesk`,
`uv run ruff check src tests`, `uv run bandit -q -r src` and `uv run pip-audit` now work from a
locked checkout.

### M-4: scanner entry extraction duplicated

`registry/scanner.py` gained `_entry_from_services(netuid, result)`; the async and sync scan loops
both call it instead of repeating the first-entry logic (the multi-entry debug log now fires on
both paths). Two missing blank lines between top-level definitions were restored.

### M-5: two hardcoded User-Agent strings

`registry/security.py::USER_AGENT` is now `f"gammadesk/{__version__} (+https://github.com/zynorr/gammadesk)"`;
`services/base.py` imports it instead of defining `gammadesk/0.1.0 (developer-cli)`.

### M-6: impossible HTTP branch

Removed `if status == 1400` from `services/saygm.py::models`.

### M-7: duplicated yes/no label in `show`

`cli/cmd_registry.py` uses the existing `_plain()` helper for `publisher_onchain_match` instead of
an identical if/else above it.

### M-8: documented pytest marker command selected the funded gate

`pytest -m "not live"` overrides the `addopts` expression (`not live and
not financial_authorization_required`), so it also selects `tests/live/test_funded_gate.py`, which
fails by design without wallet-owner authorization. Corrected in `docs/development/setup.md`,
`testing.md` and `release.md`: use plain `pytest` (default selection) or the full expression.

### L-1 to L-9

- `validation.is_private_ip` annotated with `IPv4Address | IPv6Address` instead of the private
  `ipaddress._BaseAddress`.
- `registry/cache.py`: `datetime` imported at module level.
- `registry/fetcher.py`: `_elapsed_ms(t0)` helper replaces eight inline calculations; the two
  identical `except` blocks collapsed into one `except Exception`.
- `gamma/reader.py`: dead `decimal_or_none` and its unused `Decimal` import removed;
  `_as_str_list` shared by `read_balances` / `read_deposits`.
- `services/base.py`: `openai_model_rows(data)` helper now used by the SayGM, Engy and Chutes
  adapters instead of three copies of the `{data: [...]}` parsing.
- `config.py`: unused `VERSION` / `PINNED_SDK` aliases and the import that fed them removed.
- `wallet/manager.py::wallet_exists` checks the listing only (the extra directory test was
  redundant because `list_wallets` only lists directories).
- `registry/normalizer.py`: duplicate `"dataset"` keyword removed.
- Docstrings in `fetcher.py`, `scanner.py`, `targon.py`, `signer.py`, `__init__.py` no longer
  refer to internal “Phase 2 audit” milestones; they describe the behaviour that is true today.

## 5. Important simplifications

- One HTTP/ledger path in the adapter base instead of two (roughly 70 duplicated lines gone; the
  file grows by 12 lines overall because the helpers are documented and typed).
- One service-entry extractor for both scan modes.
- One model-row parser for the three OpenAI-style catalogues.
- One User-Agent value derived from the package version.
- Dead code removed: `decimal_or_none`, `config.VERSION`/`PINNED_SDK`, the `1400` branch.

## 6. Tests added or adjusted

- Added `tests/unit/test_gamma_helpers.py::test_executor_binds_policy_after_authorization`
  (asserts `allowed_netuids` and the mint cap on the policy handed to `_execute`; uses an
  intercepted `_execute`, so no network and no broadcast path).
- The existing tests were not weakened. `test_executor_refuses_without_authorization` still
  passes unchanged (the gate runs before the SDK is touched).

## 7. Final test and tool results

| Check | Result |
|---|---|
| `uv run pytest -q --cov=gammadesk` (repo `.venv`) | 93 passed, 1 skipped, 1 deselected in 35.25 s; coverage 66% (2215 statements, 759 missed) |
| `pytest -q` in the QA venv (editable install) | 92 passed before the new test, 8.07 s; same suite |
| `RUN_LIVE=1 uv run pytest -m live -q` | 13 passed in 53.45 s |
| `uv run ruff check src tests` | All checks passed |
| `uv run bandit -q -r src` | clean (exit 0) |
| `uv run pip-audit` | no known vulnerabilities (gammadesk skipped: not on PyPI) |
| `uv build` | wheel + sdist built |
| `gammadesk --version` / `doctor --offline` | 0.1.0 (pin 11.3.16); all checks OK |
| `gamma mint --netuid 22 --amount-tao 0.01 --dry-run` | live plan printed, `NOT EXECUTED - DRY RUN` |
| `gamma mint --netuid 22 --amount-tao 0.01` (no dry-run) | refused, exit code 4, “No transaction was broadcast.” |
| `console export --out /tmp/...` | data.js written (53,518 bytes) |

Live failure note: the baseline `saygm` failure did not reproduce; the final live run passed 13/13.

## 8. Performance findings

No concurrency, caching or network-path behaviour was changed. The only timing difference is where
the venv lives: the offline suite takes 7.5 s in the Linux-native QA venv and 35 s in the repo
`.venv` on `/mnt/c` (Windows filesystem I/O). No optimisation was attempted without a benchmark.

## 9. Residual technical debt

- `BaseServiceAdapter.balance()` re-derives the hotkey-echo verification that `_signed_get` already
  computed; kept because changing `_signed_get`’s return tuple would ripple through adapters.
- CLI `--json` on a failed `balance` prints the JSON payload first and then the Rich error panel
  (pre-existing; exit code is still the ServiceError code). Left unchanged as a behaviour change,
  worth deciding before any 0.2.
- Async and sync scan implementations still coexist (different SDK clients); only entry extraction
  is shared.
- The funded execution path remains unverified against live funds by design; policy binding is
  covered by an intercepted unit test and the gate still refuses (exit 4).
- DNS resolver trust for connection pinning is unchanged and still documented in docs/security.md.
- `docs/cleanup-report.md` from the repository-slimming phase remains untracked in the working tree
  and is not part of this change.

## 10. Files modified

26 files: 15 source modules, 1 test file, `pyproject.toml`, `uv.lock`, 3 development docs and the new
baseline record (this report and the changelog are added in the same commit). Details in
`git show --stat`.

## 11. Public interface changes

- No CLI command, option, exit code or output format changed.
- No function used by tests or adapters was removed or renamed. New internal helpers:
  `BaseServiceAdapter._http_get`, `BaseServiceAdapter._record_call`, `openai_model_rows`,
  `scanner._entry_from_services`, `fetcher._elapsed_ms`, `reader._as_str_list`.
- The `User-Agent` sent to services changed to `gammadesk/0.1.0 (+https://github.com/zynorr/gammadesk)`.
- Dev dependencies widened (dev-only); runtime dependencies unchanged; SDK pin unchanged.

## 12. Outstanding recommendations

1. Decide the `--json` error-output contract (pure JSON to stdout, diagnostics to stderr).
2. Consider a small test that drives `balance()` end-to-end with a MockTransport to lock the
   `signed_hotkey_echo` label path now that `_http_get` is separated.
3. Keep an eye on the SDK surface when bumping past 11.3.x; the executor now depends on
   `bt.Subtensor(network, policy=...)` in the execution path as well as the planner.
