# Quickstart (zero funds)

Requirements: WSL2/Linux, Python ≥3.11, `uv`, a local wallet (`btcli wallet create`).

## 1. Install

```bash
cd gammadesk
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[dev]"
gammadesk --version            # gammadesk 0.1.0 (bittensor pin 11.3.16)
```

## 2. Check the environment

```bash
gammadesk doctor --offline     # SDK pin, state dirs, wallets
gammadesk doctor               # + live finney connectivity
gammadesk network              # block, TAO/USD oracle, cached snapshot info
```

## 3. Pick a wallet (names only — keys stay in ~/.bittensor)

```bash
gammadesk wallet list
gammadesk wallet select <wallet> --hotkey <hotkey>
```

Use a dedicated hotkey. No wallet yet? `btcli wallet create` makes a fresh one — no funds are
needed for anything in this guide. Funding is only needed for the (separately authorized) paid
gate.

## 4. Discover the paid-service registry

```bash
gammadesk discover             # live scan + manifest refresh (cached ~1h on-chain / 6h manifests)
gammadesk discover --refresh   # force a fresh scan + manifest refresh
gammadesk discover --offline   # cached snapshot only (explicitly labelled NOT live)
gammadesk services             # cached catalog table
gammadesk show desearch        # full detail for SN22
gammadesk show 64              # or by NetUID
```

First-run timing: `discover` makes one chain read per NetUID (143 at audit time) plus one fetch
per published manifest (~32), typically 35–60 s; afterwards `services`/`show` are instant and
`discover` reuses the cache until the snapshot is an hour old.

## 5. Free, signed, real

```bash
gammadesk balance desearch     # btauth/1 signed GET -> hotkey echo + USD balances
gammadesk balance chutes
gammadesk balance saygm
gammadesk balance engy
gammadesk balance hippius
gammadesk balance targon
gammadesk models chutes        # signed gamma model catalog with USD prices
gammadesk models saygm         # public model catalog
gammadesk models engy
```

## 6. Gamma: read, quote, plan — never broadcast

```bash
gammadesk gamma balance                    # oracle + your balances/deposits
gammadesk gamma balance --netuid 22        # + gamma_enabled + deposit at hotkey
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run --daily-cap-gamma 0.5
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --dry-run --service desearch
```

`--dry-run` prints the SDK plan (fee, effects, warnings, violations) marked
`NOT EXECUTED - DRY RUN`. Running without `--dry-run` invokes the guarded executor, which
refuses (exit 4) unless a matching wallet-owner authorization file exists
(see `docs/gamma-payments.md`).

## 7. Ledger

```bash
gammadesk ledger
gammadesk ledger --service desearch
gammadesk ledger --export csv --out ledger.csv
gammadesk ledger --export json --out ledger.json
gammadesk ledger --reconcile
```

## 8. Static console (optional)

```bash
gammadesk console export --out web/console
python -m http.server 8787 --directory web/console   # open http://localhost:8787
```

## Machine-readable output

`--json` is available on: `discover`, `services`, `show`, `balance`, `models`,
`gamma balance/deposits/spent/quote/mint/spend`, `ledger`, `wallet list`.
