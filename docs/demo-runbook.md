# Demo runbook (honest, reproducible)

Everything below runs against live finney and live services with **zero funds**.
The paid leg is intentionally NOT part of this build's demo; never fabricate it.

## Preconditions

- WSL2/Linux shell, venv installed (`uv pip install -e ".[dev]"`).
- A local hotkey selected (`gammadesk wallet select <w> --hotkey <h>`).
- Network access. State dir `~/.gammadesk` may be deleted for a pristine run.

## Sequence (≈3 minutes)

```bash
gammadesk --version
gammadesk doctor
gammadesk wallet list

# 1) DISCOVER — the on-chain services registry, fetched + normalized
gammadesk discover
#   shows services table (expect ~32 rows), verification badges, gamma/btauth flags
gammadesk services                 # same catalog offline
gammadesk discover --offline       # explicitly labelled cached / NOT live

# 2) INSPECT — one service in detail (identity, endpoints, payments, quick commands)
gammadesk show desearch
gammadesk show 64

# 3) AUTHENTICATE — real btauth/1 signed calls to six providers (free)
gammadesk balance desearch
gammadesk balance chutes
gammadesk balance saygm
gammadesk balance engy
gammadesk balance hippius
gammadesk balance targon

# 4) MODELS + PRICING — signed gamma catalog with USD prices
gammadesk models chutes --limit 10
gammadesk models saygm --limit 5

# 5) GAMMA READS + QUOTE
gammadesk gamma balance --netuid 22
gammadesk gamma quote --netuid 22 --amount-tao 0.01

# 6) PLANS (dry run — nothing broadcast)
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run

# 7) LEDGER — receipts from the signed calls above
gammadesk ledger
gammadesk ledger --reconcile

# 8) CONSOLE — static read-only export of the same data
gammadesk console export --out web/console
#   then serve: python -m http.server 8787 --directory web/console
```

## What to point out to judges

1. `discover` read `services` for all 143 netuids and fetched/normalized 32 manifests with a
   hardened fetcher; failures are classified (HTML / unreachable) rather than hidden.
2. `balance` calls are **signed** (btauth/1) and the server **echoes the same hotkey** — proof
   it verified our signature; `verification: signed_hotkey_echo` in the ledger.
3. `models chutes` returned live USD prices via a signed gamma endpoint.
4. `gamma quote` is a live chain quote; `mint/spend --dry-run` are SDK plans with fee, effects
   and policy — **no transaction was broadcast** (status `NOT EXECUTED - DRY RUN`).
5. `ledger` distinguishes local receipts, service-reported costs, snapshots and chain funding
   events; `--reconcile` flags drift. Chain `gamma_spent` is an aggregate counter — printed on
   the `gamma spent` panel.

## Optional placement demo (gate locked)

Running `gamma mint` **without** `--dry-run` demonstrates the financial safety gate: the
command exits with code 4 and explains that a wallet-owner authorization file is required.
This is intentional in the current build.

## Backup

If a live endpoint is down (as SN110 was during the audit), use `discover --offline` +
`services` + `show` (cached, clearly labelled) and keep the signed `balance` calls for the six
validated services. Do not substitute mock responses for live ones; label anything cached.
