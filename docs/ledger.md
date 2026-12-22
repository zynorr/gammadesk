# Ledger and accounting

The ledger is a local SQLite database at `~/.gammadesk/ledger.db` (override with `GAMMADESK_HOME`). It records what GammaDesk did and what services reported. It does not, and cannot, record per-request on-chain payments.

## Tables

| Table | Contents |
|---|---|
| `requests` | One row per HTTP call: UUID id, UTC time, service, netuid, service hotkey, user hotkey, operation, HTTP status, latency, reported cost (if any), cost source, payment status, verification label, notes |
| `balance_snapshots` | Service-reported balances (credited, used, remaining USD) captured after successful balance calls |
| `chain_spends` | On-chain funding events that GammaDesk itself would submit. Empty in this build; nothing was broadcast |

Request ids are UUIDs and inserts are idempotent (`INSERT OR IGNORE` on the primary key).

## Verification labels

- `signed_hotkey_echo`: the service returned 200 and echoed the signing hotkey. This is the strongest request-level label available.
- `http_observation`: a request was made and a response observed, without a hotkey match.
- Other values appear in older rows if any were imported; treat them literally.

CLI tables show short labels (`hotkey-echo`, `observed`); CSV and JSON exports keep the full
values above.

## Cost semantics

Three different things are kept apart on purpose:

1. **Local receipts**: what GammaDesk sent, when, and with what outcome.
2. **Service-reported costs**: some services include a cost header or body field. When present it is stored in `cost_usd_reported` with `cost_source` (`header` or `body`). Service balances and costs are the provider's word; the chain does not guarantee them.
3. **Chain funding events and aggregates**: `chain_spends` holds only transactions GammaDesk submitted (none so far). `gamma_spent` on chain is an aggregate counter per (netuid, service hotkey, hotkey) and is read, not written, by the ledger.

## Reconciliation

```bash
gammadesk ledger --reconcile
```

Reconciliation compares two local sources: the sum of reported costs per service against the delta of `used_usd` between the first and last balance snapshot for that service. A difference larger than 0.000001 USD is reported as a warning, as is a service with reported costs but fewer than two snapshots. The report repeats that chain spending is aggregate and that per-request chain attribution does not exist.

## Exports

```bash
gammadesk ledger --export csv --out ledger.csv
gammadesk ledger --export json --out ledger.json
```

CSV contains the requests table. JSON contains requests, chain spends and balance snapshots plus a notes field repeating the accounting limits. `gammadesk console export` embeds the same ledger data into the static console.

## What the ledger proves and does not prove

It proves GammaDesk made specific requests, at specific times, with recorded outcomes and, where the service echoed the hotkey, that its identity was accepted. It does not prove that any payment happened: no chain spend exists, service balances are reported values, and a funded reconciliation is part of the unexecuted runbook in [gamma-payments.md](gamma-payments.md).
