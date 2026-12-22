# Codebase polish baseline

Date: 2026-12-22 (UTC). Branch `polish/codebase-refinement` cut from `main` at `5751ee6`.
Environment: WSL2 Ubuntu, Python 3.14.4, bittensor 11.3.16 (pinned), uv-managed `.venv`.

The `.venv` created by `uv sync --locked --extra dev` contains only the `dev` extra (pytest,
cryptography); ruff, bandit, pip-audit and pytest-cov are not declared there, so the baseline was
measured with the QA virtualenv `/home/lawes/gd_prod_venv` (same lock, editable install).

| Check | Result |
|---|---|
| `pytest -q` (offline suite) | 92 passed, 1 skipped, 1 deselected in 7.49s |
| Coverage (`coverage run --source=src/gammadesk -m pytest -q`) | 2241 statements, 806 missed, 64% |
| `ruff check src tests` | All checks passed |
| `bandit -q -r src` | clean (exit 0) |
| `pip-audit` | no known vulnerabilities (gammadesk itself skipped: not on PyPI) |
| `uv build` | wheel and sdist built (gammadesk-0.1.0) |
| `RUN_LIVE=1 pytest -m live -q` | 12 passed, 1 failed: `saygm` balance (transient; the same test passed alone 1/1 in 4.77s on re-run) |

## Source size at baseline

54 source files, 4506 lines; 15 test files, 1438 lines.

## Findings register (from the module-by-module read)

| ID | Severity | Location | Finding |
|---|---|---|---|
| H-1 | HIGH | `gamma/executor.py` | The execution path opens `bt.Subtensor(network)` without the `bt.Policy` that the plan preview describes; the documented client-side guardrail (spend cap, allowed NetUIDs) is only applied during planning. |
| M-1 | MEDIUM | `ledger/reconciliation.py` | `NOTE` is built from a misspelled literal then patched with `.replace("Chiain", "Chain")`. |
| M-2 | MEDIUM | `services/base.py` | `_signed_get` and `_public_get` duplicate the HTTP call, JSON fallback, latency, and ledger-recording code. |
| M-3 | MEDIUM | `pyproject.toml` | `dev` extra lacks ruff, bandit, pip-audit, pytest-cov although CONTRIBUTING/testing tell contributors to run them through `uv run`. |
| M-4 | MEDIUM | `registry/scanner.py` | The async and sync scan paths duplicate service-entry extraction. |
| M-5 | MEDIUM | `registry/security.py`, `services/base.py` | Two `USER_AGENT` constants, both hardcoding “0.1.0”, and one pointing at a non-existent GitHub path. |
| M-6 | MEDIUM | `services/saygm.py` | Dead branch `if status == 1400` (impossible HTTP status). |
| M-7 | MEDIUM | `cli/cmd_registry.py` | `publisher_match_label` repeats the logic of the `_plain` helper defined below it. |
| L-1 | LOW | `utils/validation.py` | `is_private_ip` annotates with the private `ipaddress._BaseAddress`. |
| L-2 | LOW | `registry/cache.py` | Function-local `datetime` import in `is_stale`. |
| L-3 | LOW | `registry/fetcher.py` | Repeated `elapsed_ms` computation and duplicated `except` handlers. |
| L-4 | LOW | `gamma/reader.py` | Dead `decimal_or_none`; duplicated list coercion in `read_balances`/`read_deposits`. |
| L-5 | LOW | `services/saygm.py`, `engy.py`, `chutes.py` | Repeated OpenAI-style `{"data": [...]}` row extraction. |
| L-6 | LOW | `config.py` | Unused `VERSION` / `PINNED_SDK` aliases. |
| L-7 | LOW | `wallet/manager.py` | `wallet_exists` re-lists wallets after an extra directory check. |
| L-8 | LOW | several modules | Docstrings refer to internal “Phase 2 audit” milestones rather than behaviour. |
| L-9 | LOW | `registry/normalizer.py` | Duplicate keyword `"dataset"` in the category table. |

Not changed: `net.py` (security-sensitive, correct and covered by adversarial tests), wallet loading and
signing paths, the authorization gate semantics, and the SQL/database schema.
