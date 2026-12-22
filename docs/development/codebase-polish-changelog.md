# Source-code polish changelog

Only behaviour-relevant or maintenance-relevant source changes are listed; formatting-only churn
is excluded.

## Gamma execution

- `gamma/executor.py`: execution opens the Subtensor with the same client-side `bt.Policy` the
  plan was previewed under (mint cap = `amount_tao`, allowed NetUID = target netuid); documented
  that the policy is a local guardrail. Gate order and scope matching unchanged.

## Service adapters and transport

- `services/base.py`: shared `_http_get` and `_record_call` replace duplicated HTTP/JSON/latency/
  ledger code in `_signed_get` and `_public_get`; `openai_model_rows` shared parser;
  `USER_AGENT` now imported from `registry/security.py`.
- `services/saygm.py`, `services/engy.py`, `services/chutes.py`: use `openai_model_rows`; removed
  the impossible `status == 1400` branch in SayGM.
- `registry/security.py`: `USER_AGENT` built from `__version__`, pointing at the real repository.
- `registry/fetcher.py`: `_elapsed_ms` helper; merged duplicate exception handler.

## Registry

- `registry/scanner.py`: `_entry_from_services` shared by the async and sync scan paths.
- `registry/cache.py`: module-level `datetime` import.
- `registry/normalizer.py`: removed a duplicated category keyword.

## Gamma reader / ledger

- `gamma/reader.py`: `_as_str_list` shared by `read_balances` and `read_deposits`; removed dead
  `decimal_or_none` and its unused import.
- `ledger/reconciliation.py`: fixed the `NOTE` literal (no more `.replace("Chiain", ...)`).

## Wallet / CLI / utils

- `wallet/manager.py`: `wallet_exists` relies on the wallet listing only.
- `cli/cmd_registry.py`: `show` uses `_plain` for the publisher match.
- `utils/validation.py`: `is_private_ip` annotation uses public ipaddress types.
- `config.py`: removed unused `VERSION` / `PINNED_SDK` aliases.
- Docstring wording de-internalised in `__init__.py`, `registry/fetcher.py`, `registry/scanner.py`,
  `services/targon.py`, `wallet/signer.py`.

## Tooling and docs

- `pyproject.toml`, `uv.lock`: dev extra now includes `pytest-cov`, `ruff`, `bandit`, `pip-audit`;
  bittensor stays pinned at 11.3.16.
- `docs/development/setup.md`, `testing.md`, `release.md`: corrected the pytest marker commands
  (`-m "not live"` also selected the funded-gate placeholder).
- Added `docs/development/codebase-polish-report.md`, `codebase-polish-changelog.md`,
  `polish-baseline.md`.

## Tests

- `tests/unit/test_gamma_helpers.py`: added `test_executor_binds_policy_after_authorization`.
