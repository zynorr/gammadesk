# Releasing

GammaDesk is distributed from GitHub; there is no PyPI release. The release process is a repeatable checklist.

## Pre-release gates

1. `uv sync --locked --extra dev` resolves cleanly.
2. `uv run pytest` passes (default addopts deselects live and funded-gate tests).
3. `RUN_LIVE=1 uv run pytest -m live` passes on the release machine.
4. `uv run ruff check .` and `uv run ruff format --check .` are clean.
5. `uv run bandit -r src` is clean; `uv run pip-audit` reports no known vulnerabilities.
6. `uv build` produces the wheel and sdist. Inspect the wheel: `src/gammadesk/wallet/` must be present, and no wallet directory, `ledger.db`, `.env` or `authorization.json` may be inside.
7. Install the built wheel into a fresh venv from the lockfile and run `gammadesk --version`, `doctor`, `discover --offline`, `services`, `ledger`.

## Versioning

`pyproject.toml` holds the version (`0.1.x` in this snapshot). The SDK pin is exact (`bittensor==11.3.16`). Changing either requires re-running the gates and, for the SDK, the full live suite, because the code depends on specific 11.x APIs.

## What not to ship

Gate an execution change separately from a documentation release. Never enable the financial gate in a release build: `authorization.json` is created by the wallet owner, never by the CLI or the package.
