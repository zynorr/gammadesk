# GammaDesk

[![CI](https://github.com/zynorr/gammadesk/actions/workflows/ci.yml/badge.svg)](https://github.com/zynorr/gammadesk/actions/workflows/ci.yml)

**One hotkey for every paid Bittensor service.**

[Watch the 2-minute demo video](https://www.loom.com/share/cc423993369a47a4988626d07de925e8)

GammaDesk is a Python CLI and read-only web console for Bittensor's on-chain paid services. It
discovers services from the chain's `services` registry, normalises their manifests, signs requests
locally with your Bittensor hotkey (btauth/1), reads balances, plans Gamma payments as dry runs, and
records what it did in a local ledger. Financial execution is disabled in this build: no Gamma has
been minted or spent, and no paid API call has been made. See [Limitations](#limitations).

## What it does

- **Discovery**: scans the on-chain `services` registry for every subnet, fetches each manifest through a hardened fetcher, and stores a dated snapshot.
- **Manifest handling**: normalises what it can and classifies what it cannot (`manifest_ok`, `manifest_partial`, stale cache, HTML, unreachable). Publisher hotkeys are cross-checked against the on-chain service hotkey.
- **Signed requests**: btauth/1 headers produced locally with `bt.http_auth.sign`; the private key never leaves your machine.
- **Balances and catalogues**: USD balance lookups across 24 services (six service-specific adapters plus 18 manifest-verified gamma-balance services; `gammadesk balances`); model catalogues for Chutes (signed), SayGM and Engy (public).
- **Gamma**: chain state reads, live mint quotes, and SDK transaction plans with fees, effects and client-side policy. Plans are dry runs; broadcasting requires a wallet-owner authorization file and is refused otherwise.
- **Paid calls (gated)**: `gammadesk call desearch web --query ...` and `gammadesk call chutes chat --model ... --message ...` build the signed request; `--dry-run` shows it with the exact authorization scope, and execution is refused (exit 4) unless a wallet-owner authorization file matches the scope.
- **Ledger and console**: SQLite receipts with verification levels, balance snapshots, reconciliation and CSV/JSON export; `gammadesk console export` writes data for the static read-only console in `web/console/` (no wallet, keys or signing in the browser).

## Why it exists

Subnets publish paid services in the chain's `services` registry: each entry points at a manifest with
endpoints, a `btauth/1` block, a `gamma` payment block and a balance URL. Consuming them means writing
the same glue every time: finding entries, parsing manifests that differ, checking publisher hotkeys,
signing with provider-specific path conventions, and tracking spend.

`btcli` exposes the chain and the raw `query services` read; each provider console serves only its own
service. GammaDesk puts the consumer-side pieces in one tool.

## Verified service integrations

"Verified" means a signed btauth/1 balance request returned HTTP 200 and the service echoed the
signing hotkey back (zero funds). Paid endpoints have not been called on any service.

| Service | NetUID | Verified functionality |
|---|---:|---|
| Desearch | 22 | Signed balance request; pricing document |
| Chutes | 64 | Signed balance request; signed Gamma model catalogue with USD prices |
| SayGM | 28 | Signed balance request; public model catalogue |
| Engy | 53 | Signed balance request; public model catalogue |
| Hippius | 75 | Signed balance request |
| Targon | 4 | Signed balance request |

18 further services share the standard gamma balance schema and are handled by the manifest-driven
adapter (verified 2026-12-22; one signed balance request each via `gammadesk balances`):
SN19 blockmachine, 23 Trishool, 24 ms.computer sandboxes, 26 Pocket, 34 Yugos, 51 Lium,
67 Harnyx Research, 76 Ormas, 81 Reliquary, 85 VIDAIO, 90 KubeTEE, 91 Ephemeris, 94 Cathedral,
105 Beam, 116 Carbon, 118 Ditto, 127 Zils, 130 Atlasbox.

Discovery covers every entry in the current registry scan; 24 services have a verified balance
adapter. Paid operations (`gammadesk call ...`) exist behind the authorization gate; none has been
executed live.

## Requirements

- Linux or WSL2. The Bittensor SDK does not ship native Windows wheels.
- Python 3.11 or newer (developed and tested on 3.14.4).
- A wallet under `~/.bittensor/wallets`; a fresh unfunded hotkey is enough for everything except the gated paid path.
- Network access to finney and the service endpoints you query.

## Installation

```bash
git clone https://github.com/zynorr/gammadesk.git
cd gammadesk
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
gammadesk --version
```

The exact locked set is `uv sync --locked --extra dev` (SDK pinned at `11.3.16`, `uv.lock` committed).

## Quickstart (zero funds)

```bash
gammadesk doctor --offline     # environment, SDK pin, state dirs
gammadesk wallet list          # local wallets (names only)
gammadesk wallet select <wallet> --hotkey <hotkey>
gammadesk discover             # registry scan plus manifest fetch (35-60 s the first time)
gammadesk services             # cached catalog, works offline afterwards
gammadesk show desearch        # manifest, endpoints, payments, next commands
gammadesk balance desearch     # signed btauth/1 balance request
gammadesk balances             # all 24 verified services in one table
gammadesk ledger               # local receipts with verification levels
```

Commands that need a selected hotkey: `balance`, `balances`, `models <service>`, `call` and the
`gamma` subcommands. `discover`, `services`, `show`, `ledger` and the console work without one.

Full walkthrough: [docs/getting-started.md](docs/getting-started.md). Every command and option:
[docs/cli-reference.md](docs/cli-reference.md).

## Gamma operations

```bash
gammadesk gamma balance --netuid 22
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run --daily-cap-gamma 0.5
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run
```

Reads and quotes come from the chain. Plans come from the SDK's `plan()` on `bt.MintGamma` and
`bt.SpendGamma` under a client-side `bt.Policy`; every plan is printed as `NOT EXECUTED - DRY RUN`.
Running mint or spend without `--dry-run` attempts execution, which is refused (exit code 4) unless
`~/.gammadesk/authorization.json` matches the exact operation scope. A successful plan is not a
payment; see [docs/gamma-payments.md](docs/gamma-payments.md).

## Console

```bash
gammadesk console export --out web/console
python -m http.server 8787 --directory web/console
```

`data.js` is generated from the cached catalog and the local ledger and is not committed; until you
export, the page shows an empty state with the command to run. The console is static and read-only: no
wallet, keys or signing in the browser.

## Architecture

```mermaid
flowchart TD
    subgraph chain["Bittensor mainnet"]
        REG["services registry"]
        GSTATE["gamma state"]
    end
    subgraph registry["registry/"]
        SCAN["scanner"]
        FETCH["fetcher<br/>HTTPS only, pinned IP"]
        NORM["normalizer"]
    end
    MAN["service manifests<br/>untrusted HTTPS input"]
    CAT[("cached catalog<br/>NormalizedService")]
    ADAPT["services/* adapters"]
    GAM["gamma/ reader, quotes, planner"]
    SIGN["wallet/<br/>identity, btauth/1 signer, safety gate"]
    SVC["subnet service endpoints"]
    LED[("ledger/ SQLite<br/>requests, snapshots, chain_spends")]
    CLI["cli/ Typer + Rich"]
    CON["web/console<br/>static, read-only"]
    SCAN --> REG & FETCH
    FETCH --> MAN & NORM
    NORM --> CAT
    CAT --> ADAPT & GAM & CLI
    ADAPT --> SIGN & LED
    SIGN -->|"btauth/1 signed GET"| SVC
    GAM --> GSTATE & CLI
    LED --> CLI
    CLI --> CON
```

Details: [docs/architecture.md](docs/architecture.md).

## Security

- Keys are loaded only through the Bittensor SDK from `~/.bittensor/wallets`; GammaDesk never prints, stores or transmits key material. Logs redact signatures.
- Manifest fetching is HTTPS only with private and link-local destinations rejected at every redirect hop (NAT64-aware), a 1 MB cap, a 10 s timeout and at most three redirects. Outbound HTTP clients pin the validated IP and keep the hostname for TLS SNI and the `Host` header.
- Manifest-declared URLs are re-validated before any signed request is attached to them.
- Transaction execution needs an exact-scope wallet-owner authorization file. `bt.Policy` is a client-side SDK guardrail, not an on-chain limit.

Full threat notes, including the DNS resolver trust assumption: [docs/security.md](docs/security.md).

## Limitations

- No Gamma mint or spend has been executed. The financial gate is closed.
- No paid API call has been made. A 402 insufficient-balance response recorded during testing is not a payment.
- Balances and costs are service-reported; the chain does not guarantee them.
- `gamma_spent` is an aggregate chain counter keyed by (netuid, service hotkey, hotkey). Per-request on-chain attribution does not exist.
- The console is a static export; the browser holds no keys and signs nothing.
- Linux and WSL2 only for now.

Complete list: [docs/limitations.md](docs/limitations.md).

## Documentation

Guides: [getting started](docs/getting-started.md) · [CLI reference](docs/cli-reference.md) ·
[configuration](docs/configuration.md) · [services](docs/services.md) ·
[authentication](docs/authentication.md) · [gamma payments](docs/gamma-payments.md) ·
[ledger](docs/ledger.md). Reference: [architecture](docs/architecture.md) ·
[security](docs/security.md) · [troubleshooting](docs/troubleshooting.md) ·
[limitations](docs/limitations.md) · [design decisions](docs/engineering/decisions.md).

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, style gates and how to add a service adapter.
Setup: [docs/development/setup.md](docs/development/setup.md). Tests:
[docs/development/testing.md](docs/development/testing.md).

## Hackathon

Developed for the 2026 Bittensor Global Hackathon (Track 2: Developer Tools and Infrastructure).
Implementation began on 22 December 2026; no pre-existing application code was reused.

## License

MIT. See [LICENSE](LICENSE).
