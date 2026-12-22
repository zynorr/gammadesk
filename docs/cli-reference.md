# CLI reference

All commands are shown with their current `--help` output checked against the installed build. Global options: `--version` prints the version and quits; `--help` works on every command and subcommand.

## Conventions

- `--json` is available on all data commands and prints exactly one machine-readable JSON document to stdout.
- JSON error contract: a failed `--json` command prints one error document on stdout (`{"error": {"type", "message", "remediation", "exit_code"}}`), prints a one-line human note to stderr, keeps the same exit code, and does not print a partial data payload before the error.
- Exit codes: `0` success, `2` validation or usage error, `3` network, chain or service error, `4` financial authorization required, `5` security violation, `1` unexpected error.
- In human mode errors print a panel with a remediation line instead of a traceback. Set `GAMMADESK_LOG_LEVEL=DEBUG` for structured logs (sensitive headers are redacted).
- A selected wallet is required by `balance`, `balances`, `models`, `call` and the `gamma` subcommands (names only; keys stay in `~/.bittensor`).

## Core commands

### `gammadesk doctor [--offline]`
Checks Python version, SDK import and pin, state directory writability, discovered wallets and the financial gate state, grouped under Environment, SDK, Wallet and Network. With connectivity (the default) it also prints the current block. Exits non-zero if a critical check fails.

### `gammadesk network`
Prints the configured network, current block, the TAO/USD oracle values and what the local cache holds (snapshot time, block, service count).

### `gammadesk discover [--refresh] [--offline] [--no-names] [--json]`
Scans the on-chain `services` registry and refreshes manifests where stale.

- `--refresh`: force a live scan and manifest refetch, ignoring caches.
- `--offline`: use only the cached snapshot (labelled not live).
- `--no-names`: skip subnet-name lookups (faster; names appear as `-`).
- Default: a live scan runs when the cache is missing or older than one hour; otherwise the cached snapshot is used and the note says so.

First live run takes roughly 35 to 60 seconds. Output is a table (SN, service, category, manifest status, gamma, btauth, balance URL, checked time) plus counts per verification class.

### `gammadesk services [--json]`
Prints the cached catalog with no network access. Errors if no cache exists yet.

### `gammadesk show <netuid|name> [--json]`
Resolves a NetUID or a name substring against the cached catalog and prints identity, endpoints, payments, publisher match and next commands. Example: `gammadesk show desearch`, `gammadesk show 22`.

### `gammadesk balance <service> [--json]`
Makes a signed btauth/1 balance request to the service and prints the result: hotkey, credited/used/remaining USD, HTTP status, latency and the verification label (`signed_hotkey_echo` when the service echoed the signing hotkey). Records a receipt and a balance snapshot in the ledger. Free, read-only.

### `gammadesk balances [--json]`
Signed btauth/1 balance lookup for every service with a verified adapter (24 at the 2026-12-22 scan: six service-specific adapters plus 18 manifest-verified gamma-balance services). Prints one table: HTTP status, verification label, credited/used/remaining USD and an error note. Per-service failures are isolated: the command still exits 0 and lists the failure; use `gammadesk balance <service>` for a single strict check. `--json` prints the rows as a JSON array. A full run makes one signed GET per service and took about 47 s.

### `gammadesk models <service> [--limit N] [--json]`
Lists a service model catalogue. Chutes uses a signed gamma endpoint with USD prices per million tokens; SayGM and Engy are public. Default limit 25 rows.

### `gammadesk ledger [--service S] [--limit N] [--export csv|json] [--out PATH] [--reconcile] [--json]`
Shows local receipts (default 25 rows) with time, service, operation, HTTP status, latency, reported cost, payment status and verification. `--export` writes CSV or JSON (default `ledger_export.<fmt>`). `--reconcile` compares service-reported cost sums with balance snapshot deltas and prints warnings on drift; a note repeats the aggregate nature of chain spending.

## Calls (paid, gated)

### `gammadesk call desearch web --query Q --max-cost-usd X [--start N] [--dry-run] [--json]`
### `gammadesk call chutes chat --model M --message TEXT --max-cost-usd X [--dry-run] [--json]`

Paid operations need a selected wallet (the authorization scope includes the user hotkey). `--dry-run` prints the prepared request (method, signed path or URL, per-search cost estimate where available) and the exact authorization scope; nothing is signed or sent. `--dry-run --json` returns `{dry_run, preview, authorization_scope}`.

Without `--dry-run` the request is attempted and refused with exit code 4 ("Financial execution is disabled in this build. No paid request was sent.") unless `~/.gammadesk/authorization.json` has an `approved_by` field and a `scope` whose every value matches as a string:

`action=paid_api_call`, `operation` (`desearch.web_search` or `chutes.chat_completions`), `netuid`, `service_hotkey`, `hotkey`, `max_cost_usd`, `network`.

On success the response is printed (`--json` carries it under `data`) and a ledger receipt is recorded (`verification=http_observation`, `payment_status=unknown`, or `charged_service_credit` when the body reports a cost field, `cost_source=body`). The Desearch call also refuses when the pricing document's per-search estimate exceeds `max_cost_usd`. No paid call has been executed against mainnet in this build; the path is covered by offline tests only.

## Wallet

### `gammadesk wallet list [--json]`
Lists wallet directories and hotkey names under `~/.bittensor/wallets` (names only).

### `gammadesk wallet select <wallet> --hotkey <hotkey>` (alias `-H`)
Validates the pair exists and stores it in `~/.gammadesk/config.json`. Prints the public hotkey and coldkey addresses.

## Gamma

### `gammadesk gamma balance [--netuid N] [--json]`
Prints the TAO/USD oracle, the coldkey's gamma balances and deposits. With `--netuid` it also shows `gamma_enabled` and the deposit at the selected hotkey for that subnet.

### `gammadesk gamma deposits [--json]`
Lists the coldkey's gamma deposits across subnets.

### `gammadesk gamma spent --netuid N [--service-hotkey SS58] [--json]`
Reads the chain's aggregate `gamma_spent` counter for (netuid, service hotkey, hotkey). The default service hotkey comes from the cached registry. This is a counter per hotkey and service; it cannot be attributed to individual requests.

### `gammadesk gamma quote --netuid N --amount-tao X [--json]`
Asks the chain what `X` TAO would mint in gamma. Read-only. Prints expected gamma, its USD value (1 gamma = 1 USD), alpha burned, TAO value, quote time and block.

### `gammadesk gamma mint --netuid N --amount-tao X [--daily-cap-gamma G] [--max-spend-tao T] [--dry-run] [--json]`
Builds a `MintGamma` plan: fee, effects (including the 5 percent quote fall guard), warnings, violations and the client-side policy, labelled `NOT EXECUTED - DRY RUN`. With `--dry-run` it only prints the plan. Without it, execution is attempted and refused with exit code 4 unless the wallet-owner authorization file matches the exact scope.

### `gammadesk gamma spend --netuid N --amount-gamma G [--service NAME] [--service-hotkey SS58] [--max-spend-tao T] [--dry-run] [--json]`
Builds a `SpendGamma` plan at the registry-verified service hotkey (or the exact hotkey you pass; it must match the on-chain entry). Minimum spend is 0.1 gamma. Without a deposit the plan is returned with a violation. Same dry-run and gate behaviour as `mint`.

## Console

### `gammadesk console export [--out DIR]`
Writes `data.js` (cached registry plus ledger export) into `DIR` (default `web/console`). Serve that directory with any static server, for example `python -m http.server 8787 --directory web/console`. The page is read-only: no wallet, no signing.

## Example session (zero funds)

```bash
gammadesk doctor --offline
gammadesk discover
gammadesk show desearch
gammadesk balance desearch
gammadesk balance chutes
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run
gammadesk ledger --reconcile
gammadesk console export --out web/console
```
