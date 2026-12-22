# Development setup

GammaDesk is developed and tested on WSL2 Ubuntu with Python 3.14.4 and `bittensor==11.3.16`. Linux works the same way. Native Windows is not supported because the SDK ships no Windows wheels.

## Environment

```bash
git clone https://github.com/zynorr/gammadesk.git
cd gammadesk
uv sync --locked --extra dev          # exact locked dependencies plus dev tools
uv pip install -e ".[dev]"           # or: editable install on top of your own venv
```

`uv sync --locked` installs from `uv.lock`. Do not upgrade the SDK casually: the code is written against the 11.3.16 API surface (`sub.plan`, `bt.Policy`, `bt.http_auth.sign`, `services` storage, gamma reads) and the offline tests assert its behaviour.

Runtime layout: `src/gammadesk/` (package), `tests/` (unit, integration, security, live), `web/console/` (static console), `docs/` (this documentation), `submission/` (hackathon artefacts).

## Everyday commands

```bash
uv run pytest -m "not live"          # offline suite, the default gate
uv run ruff check .                  # lint
uv run ruff format --check .         # formatting
uv run bandit -r src                 # security scan
uv run pytest --cov=gammadesk -m "not live"
```

`uv run` resolves the project venv from `uv.lock`; plain `pytest` works too once the venv is active.

## Running against the network

Live tests hit mainnet reads and service balance endpoints and are excluded from the default run:

```bash
RUN_LIVE=1 pytest -m live -v
```

They only perform read-only and signature checks. The financial test marker (`financial_authorization_required`) is deselected by default and must stay that way; see [testing.md](testing.md).

## State directory

By default everything lives in `~/.gammadesk`: `config.json` (selected wallet and hotkey), `cache/` (snapshots, catalog, manifest bodies), `ledger.db`, and, only if you create it, `authorization.json`. Set `GAMMADESK_HOME` to isolate test or demo runs.
