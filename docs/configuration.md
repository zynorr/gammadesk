# Configuration and local state

GammaDesk keeps all of its state under `GAMMADESK_HOME` (default `~/.gammadesk`). Nothing is stored in the repository and nothing is sent anywhere except the requests you trigger.

## State layout

| Path | Purpose |
|---|---|
| `config.json` | Selected network, wallet and hotkey (written by `wallet select`) |
| `cache/registry.json` | Last on-chain `services` snapshot (block, time, entries) |
| `cache/normalized.json` | Normalised catalog used by `services`, `show`, adapters |
| `cache/manifests/<netuid>.json` | Raw manifest bodies with ETag and Last-Modified for conditional refresh |
| `cache/meta.json` | Refresh timestamps |
| `ledger.db` | SQLite ledger: `requests`, `chain_spends`, `balance_snapshots` |
| `authorization.json` | Wallet-owner financial authorization. Absent by default; never created by GammaDesk |

## Environment variables

| Variable | Read by | Effect |
|---|---|---|
| `GAMMADESK_HOME` | GammaDesk | Override the state directory (useful for tests and demos) |
| `BT_NETWORK` | GammaDesk and SDK | Network name (`finney`, `test`, `local`) or a websocket endpoint. Takes precedence over `config.json` |
| `BT_WALLET_PASSWORD` | Bittensor SDK | Password for an encrypted keyfile during unattended signing |
| `BT_WALLET_PATH` | GammaDesk wallet listing | Alternative wallets directory (default `~/.bittensor/wallets`) |
| `GAMMADESK_LOG_LEVEL` | GammaDesk logging | `INFO` by default; `DEBUG` for structured request logs (redacted) |

Network precedence: `BT_NETWORK` environment variable, then `config.json`, then `finney`.

## Cache windows

- On-chain registry snapshot: considered stale after one hour. `discover` re-scans automatically when stale or when `--refresh` is passed.
- Manifests: refreshed when older than six hours, using conditional requests (ETag / Last-Modified) where the host supports them. A failed refetch with a cached 200 body falls back to the cached body labelled `manifest_stale_cache`.
- `--offline` never performs network calls and labels the snapshot as cached.

Delete `cache/` to force a cold rebuild; `discover --refresh` is usually enough.

## Financial authorization file

The only input that can unlock broadcasting. It is a JSON document the wallet owner writes by hand; the CLI never creates or edits it.

```json
{
  "approved_by": "<name>",
  "approved_at": "2026-12-22T10:00:00Z",
  "scope": {
    "action": "mint_gamma",
    "netuid": 22,
    "hotkey": "<your hotkey ss58>",
    "amount_tao": "0.01",
    "daily_spend_cap_gamma": "0.5",
    "network": "finney"
  }
}
```

Spend operations use `action: "spend_gamma"` with `service_hotkey` and `amount_gamma` in scope. Every field is compared as a string with no tolerance; any mismatch refuses the operation with exit code 4. See [gamma-payments.md](gamma-payments.md) for the full runbook.
