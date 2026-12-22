# Troubleshooting

Known failure modes and what to do about them. Error panels include a remediation line; exit codes are listed in [cli-reference.md](cli-reference.md).

## Environment and install

**`pip` / `venv` errors on the system Python.** Use uv: `uv venv && source .venv/bin/activate && uv pip install -e ".[dev]"`, or `uv sync --locked --extra dev` for the exact dependency set.

**Windows cannot install the SDK.** The Bittensor SDK ships no native Windows wheels. Use WSL2 and run everything inside it.

**`gammadesk doctor` reports an SDK version mismatch.** The package pins `bittensor==11.3.16`. If another version is installed in the environment, recreate the environment from `uv.lock`.

## Wallet

**`No wallet selected.` (exit 2).** Run `gammadesk wallet list`, then `gammadesk wallet select <wallet> --hotkey <hotkey>`. No wallets listed: create one with `btcli wallet create`.

**`Could not load hotkey ...` with a password error.** The keyfile is encrypted. Set `BT_WALLET_PASSWORD` in the environment for unattended signing, or unlock it interactively first.

## Network and chain

**`discover` fails or hangs around connection setup.** Check connectivity with `gammadesk network` or `gammadesk doctor`. Set `BT_NETWORK` if you use a different endpoint. Cached data still works: `gammadesk discover --offline` and `gammadesk services`.

**Errors mentioning `dns_fail`.** A DNS lookup failed during URL validation. The fetcher already retries transient failures up to three times; repeat the command. A persistent failure means the host does not resolve from this machine.

**Manifest classified `unreachable` or `html_not_manifest`.** The host was down or served a web page instead of JSON on the last scan. That is a property of the provider, not an error in GammaDesk. Old good data is served as `manifest_stale_cache` when available. `gammadesk discover --refresh` retries.

**Gamma quote fails.** The subnet may not exist or gamma may be disabled there. Check `gammadesk gamma balance --netuid N` for `gamma_enabled` and the oracle values. Minting also needs a fresh TAO/USD oracle feed.

## Service calls

**Balance returns 401.** The signature was rejected. Common causes: a clock that is off (nonce window is 10 seconds past, 2 seconds future), or a manifest that changed its signing convention. Check the system clock and re-run; if it persists, treat the service as unsupported until its adapter is updated.

**Balance returns 402 `insufficient_balance`.** The hotkey has no credit at the service. This is not an error in signing; it means no paid call can be made yet. Gamma credit funding is the unexecuted runbook in [gamma-payments.md](gamma-payments.md).

**Balance returns 429.** Hippius rate-limits brand-new hotkeys (seen as `new_account_limit` during testing). Use a hotkey the service has already seen, or retry later.

**Hippius is slow.** Its balance endpoint took around three seconds during audits. That is the service.

## Gamma planning

**Spend plan shows a violation about no deposit.** Expected on a hotkey that has never received gamma. Funding a deposit is the gated path.

**Plan shows a policy violation.** The plan spend exceeded `--max-spend-tao` or the NetUID was outside the allowed list. Raise the cap deliberately or fix the inputs.

**`gamma mint` exits with code 4.** That is the execution gate: no matching `~/.gammadesk/authorization.json`. It is the default and intended behaviour; pass `--dry-run` for planning.

**`service hotkey does not match the on-chain services entry`.** The registry entry moved or the cached catalog is stale. Run `gammadesk discover --refresh`.

## Cache and ledger

**Catalog looks stale.** `gammadesk discover --refresh`, or delete `~/.gammadesk/cache` and scan again.

**Ledger empty.** It fills after signed calls: `gammadesk balance desearch` records a receipt and a snapshot. `GAMMADESK_HOME` pointing at another directory explains unexpectedly empty state.

**Console shows old data.** The page reads `web/console/data.js`. Re-run `gammadesk console export --out web/console` after new activity.
