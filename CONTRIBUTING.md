# Contributing to GammaDesk

## Ground rules

- Never weaken or bypass the financial execution gate. Tests must never submit real
  transactions or paid API requests; the `financial_authorization_required` marker
  stays deselected by default.
- The Bittensor SDK is pinned (`bittensor==11.3.16`). An SDK bump is a deliberate
  change: update `pyproject.toml` and `uv.lock` together, re-check call sites against
  the installed package, and update the tests.
- No secrets in commits. `.env` files, wallet material, `authorization.json` and
  `ledger.db` are gitignored. Never paste keys or mnemonics into issues or PRs.

## Development environment

WSL2 or Linux, Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/zynorr/gammadesk.git
cd gammadesk
uv sync --locked --extra dev
uv run gammadesk --version
```

`uv run` executes inside the project environment; you do not need to activate it.

## Tests and gates

```bash
uv run pytest -q                      # offline suite (unit, integration, security)
RUN_LIVE=1 uv run pytest -m live -q   # read-only live checks against finney and services, zero funds
uv run ruff check src tests
uv run bandit -q -r src
uv run pip-audit
```

CI (`.github/workflows/ci.yml`) runs `uv sync --locked --extra dev`, ruff, bandit, the offline
suite and pip-audit on every push and pull request; a change should pass the same commands
locally. The repository pins Python 3.14 in `.python-version`; uv installs it on demand.

Pytest markers are declared in `pyproject.toml`: `unit`, `integration`, `security`,
`live`, `financial_authorization_required`. The default `addopts` deselects `live` and
the funded marker. Live tests create a throwaway hotkey and only make unsigned reads
or signed balance requests; they never spend.

## Adding a service adapter

1. Run `gammadesk discover` and note the service entry (NetUID, service hotkey,
   manifest URL, declared endpoints) with `gammadesk show <netuid>`.
2. Subclass `BaseServiceAdapter` in `src/gammadesk/services/<name>.py`. The base
   class handles signing, HTTP, URL safety, ledger recording and the hotkey echo
   check. Set `balance_uses_hotkey_query` when the provider expects the hotkey
   inside the signed query string, and `fallback_balance_url` only as a constant
   for a provider whose manifest omits it. Add `models()` if the provider has a
   catalogue.
3. Register the adapter in `src/gammadesk/services/registry.py` (`ADAPTERS` and
   `NETUID_TO_ADAPTER`).
4. Add tests: a unit test for any parsing, an integration test using a manifest
   fixture, and a live test only if a read-only balance call works with zero funds.
   Paid-call previews stay gated (`paid_operation_blocked`).
5. Document the service in `docs/services.md`: NetUID, what is verified, signing
   conventions. Say clearly whether a capability is declared in the manifest or was
   actually exercised.

If the service uses the standard gamma balance schema (`{hotkey, credited_usd, used_usd,
remaining_usd}`) with a `btauth/1` balance URL, no new class is needed: verify it live (HTTP 200,
hotkey echoed, one of the two path conventions) and add its netuid to `GENERIC_BALANCE_NETUIDS` in
`src/gammadesk/services/registry.py` with the convention flag.

## Adding a regression test

Every bug fix gets a test that fails without the fix. Manifest fixtures live in
`tests/fixtures/manifests/<netuid>.raw` (raw bodies captured from the live registry),
with `tests/fixtures/services_v2.json` and `manifests_report.json` describing the
on-chain entries at capture time; they contain public on-chain data only. To cover a
new manifest shape, add the raw body, wire the case into
`tests/integration/test_normalizer.py`, and add parser assertions for the fields that
matter.

## Code style

- `ruff` config lives in `pyproject.toml` (line length 110, curated rule set). Run it
  before pushing.
- Use `Decimal` for money values and keep them as strings at the boundary.
- Raise `gammadesk.utils.errors.*` with a remediation string; the CLI boundary turns
  those into stable exit codes (0 ok, 2 validation, 3 network, 4 financial
  authorization required, 5 security).
- Comments should explain protocol facts and non-obvious choices (why a path is signed
  a certain way, why a plaintext field is escaped). Do not narrate the next line.
- New runtime dependencies need a reason; the current set is deliberately small.

## Pull requests

- One topic per PR. In the description: what changed, what you ran, and confirmation
  that the financial gate was not touched.
- If behaviour changes, update the affected `docs/` page in the same PR.
- Expect the offline suite, ruff and bandit to pass.
