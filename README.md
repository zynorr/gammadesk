# GammaDesk

**One hotkey for every paid Bittensor service.**

GammaDesk gives developers one client for Bittensor's on-chain services: it reads the
`services` registry from the chain, fetches and normalises the published service
manifests, signs requests locally with your Bittensor hotkey (btauth/1), shows the
USD balances six services report for that hotkey, prepares Gamma payment operations
as dry-run plans, and keeps a local ledger of everything it did.

It is a hackathon build (2026 Bittensor Global Hackathon, Track 2: Developer Tools
and Infrastructure). Everything described as working below runs with zero funds.
Financial execution is disabled: no Gamma has been minted or spent, and no paid API
call has been made. See [docs/limitations.md](docs/limitations.md).

![Services Explorer](docs/assets/services-explorer.png)

## Why GammaDesk exists

Bittensor subnets can publish paid services in the chain's `services` registry.
Each entry points at a manifest with endpoints, a payment block (`gamma`, `btauth/1`)
and a balance URL. At the time of writing 32 subnets had done so (observed at block
9,775,155 on 2026-12-22; the registry changes over time).

Using those services means writing the same glue every time: loop over roughly 143
NetUIDs to find registry entries, fetch and parse manifests that differ from each
other, check that a manifest belongs to the on-chain service hotkey, sign requests
with the right path conventions, work out how each provider reports balances and
prices, and track what you spent. btcli exposes the chain itself and its raw
`query services` read; each provider console serves only its own service.

GammaDesk puts the consumer-side pieces in one tool: discovery, manifest handling,
signing, balance reads, payment planning and a local ledger.

## What it provides

- **Discovery**: scans the on-chain `services` registry for every subnet, fetches
  each manifest through a hardened fetcher, and stores a dated snapshot.
- **Manifest handling**: normalises what it can and classifies what it cannot
  (`manifest_ok`, `manifest_partial`, stale cache, HTML, unreachable, and so on)
  instead of failing the scan. Publisher hotkey fields are cross-checked against
  the on-chain service hotkey.
- **Signed requests**: btauth/1 headers produced locally with
  `bt.http_auth.sign`; the private key never leaves your machine.
- **Balances**: USD balance lookups across six live service adapters.
- **Model catalogues and pricing**: Chutes (signed), SayGM and Engy (public).
- **Gamma**: chain state reads, live mint quotes, and SDK transaction plans with
  fees, effects and client-side policy. Plans are dry runs. Broadcasting requires
  a separate wallet-owner authorization file and is refused otherwise.
- **Ledger**: SQLite receipts with verification levels, balance snapshots,
  reconciliation, and CSV/JSON export.
- **Console**: `gammadesk console export` writes data for the static read-only web
  console in `web/console/`. No wallet, keys or signing in the browser.

## Verified integrations

"Verified" means a signed btauth/1 balance request returned HTTP 200 and the
service echoed the signing hotkey back (confirmed 2026-12-22, zero funds). Paid
endpoints were not called on any service.

| Service | NetUID | Verified functionality |
|---|---:|---|
| Desearch | 22 | Signed balance request; pricing document |
| Chutes | 64 | Signed balance request; signed Gamma model catalogue with USD prices |
| SayGM | 28 | Signed balance request; public model catalogue |
| Engy | 53 | Signed balance request; public model catalogue |
| Hippius | 75 | Signed balance request |
| Targon | 4 | Signed balance request |

Keep the coverage tiers apart. At the 2026-12-22 observation: 32 services
discovered, 31 of 32 manifests fetched (27 normalised cleanly, 1 partially, 3
returned HTML, 1 host unreachable), 6 services authentication and balance tested,
0 services paid-tested.

## Requirements

- Linux or WSL2. The Bittensor SDK does not ship native Windows wheels.
- Python 3.11 or newer. GammaDesk was developed and tested on Python 3.14.4.
- A local Bittensor wallet under `~/.bittensor/wallets`. A fresh hotkey with no
  funds is enough for everything except the gated paid path.
- Network access to finney and to the service endpoints you query.

## Install

```bash
git clone https://github.com/zynorr/gammadesk.git
cd gammadesk
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
gammadesk --version
```

Or install the locked dependency set exactly:

```bash
uv sync --locked --extra dev
```

The Bittensor SDK is pinned at `11.3.16` and `uv.lock` is committed.

## Quickstart (zero funds)

```bash
gammadesk doctor --offline     # environment, SDK pin, state dirs

gammadesk wallet list          # local wallets (names only)
gammadesk wallet select <wallet> --hotkey <hotkey>

gammadesk discover             # live registry scan plus manifest fetch (about 35-60 s the first time)
gammadesk services             # cached catalog, works offline afterwards
gammadesk show desearch        # manifest, endpoints, payments, quick commands
gammadesk balance desearch     # signed btauth/1 balance request
gammadesk ledger               # local receipts with verification levels
```

Commands that need a selected hotkey: `balance`, `models <service>` and the `gamma`
subcommands. `discover`, `services`, `show`, `ledger` and the console work without
one. The first `discover` does one chain read per NetUID plus one fetch per
manifest; results are cached for about one hour (on-chain snapshot) and six hours
(manifests).

Full walkthrough: [docs/getting-started.md](docs/getting-started.md). Every command
and option: [docs/cli-reference.md](docs/cli-reference.md).

## Gamma operations

```bash
gammadesk gamma balance --netuid 22
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run --daily-cap-gamma 0.5
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run
```

Reads and quotes come from the chain. Plans come from the SDK's `plan()` on
`bt.MintGamma` and `bt.SpendGamma` under a client-side `bt.Policy`; every plan is
printed as `NOT EXECUTED - DRY RUN`. Running mint or spend without `--dry-run`
attempts execution, which is refused (exit code 4) unless
`~/.gammadesk/authorization.json` matches the exact operation scope. A successful
plan is not a payment; see [docs/gamma-payments.md](docs/gamma-payments.md).

## Architecture

```
Bittensor finney                  service manifests (HTTPS)
      |                                   |
      v                                   v
 registry/scanner ---------------> registry/fetcher (hardened, pinned IP)
      |                                   |
      '----------> registry/normalizer <-'
                        |
                        v
            cached service catalog (NormalizedService)
                        |
      +-----------------+------------------+
      v                                    v
 services/* adapters                 gamma/reader quotes planner
 (signer -> HTTP -> ledger)          (reads, quote, dry-run plans, gate)
      |                                    |
      +----------> wallet/ (names, keys via SDK, btauth signer, safety gate)
                        |
                        v
                 ledger/ (SQLite: requests, chain_spends, balance_snapshots)
                        |
                        v
              cli/ (Typer + Rich)  and  console export -> web/console/
```

Details: [docs/architecture.md](docs/architecture.md).

## Security model (short version)

- Keys are loaded only through the Bittensor SDK from `~/.bittensor`; GammaDesk
  never prints, stores or transmits key material. Logs redact signatures.
- Manifest fetching is HTTPS only with private and link-local destinations
  rejected at every redirect hop (NAT64-aware), a 1 MB cap, a 10 s timeout and at
  most three redirects. Outbound HTTP clients pin the validated IP and keep the
  hostname for TLS SNI and the `Host` header.
- Manifest-declared URLs are re-validated before any signed request is attached
  to them.
- Transaction execution needs an exact-scope wallet-owner authorization file.
  `bt.Policy` is a client-side SDK guardrail, not an on-chain limit.

Full threat notes, including the DNS resolver trust assumption:
[docs/security.md](docs/security.md).

## Limitations (short version)

- No Gamma mint or spend has been executed. The financial gate is closed.
- No paid Desearch search or paid Chutes inference has been called. The 402
  insufficient-balance response recorded during testing is not a paid call.
- Balances and costs are service-reported; the chain does not guarantee them.
- `gamma_spent` is an aggregate chain counter keyed by (netuid, service hotkey,
  hotkey). Per-request on-chain attribution does not exist.
- The console is a static export; the browser holds no keys and signs nothing.
- Linux and WSL2 only for now; Windows native is untested because the SDK
  provides no native wheels.

Complete list: [docs/limitations.md](docs/limitations.md).

## Screens

![Service detail](docs/assets/service-details.png)
![Usage ledger](docs/assets/usage-ledger.png)
![Gamma overview](docs/assets/gamma-overview.png)

The console data file `web/console/data.js` is a cached snapshot (block 9,774,655,
scanned 2026-12-22 00:45 UTC) and the UI labels it as cached. Regenerate it with
`gammadesk console export --out web/console`.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow, style gates and how to add
a service adapter. Environment setup is in
[docs/development/setup.md](docs/development/setup.md); the test layout and markers
are in [docs/development/testing.md](docs/development/testing.md).

At the last full run: 92 offline tests passed (1 skipped live, 1 deselected
financial), 13 live tests passed, ruff and bandit clean, pip-audit clean,
coverage 64 percent. The recorded audit summary is in
[docs/engineering/verification-summary.md](docs/engineering/verification-summary.md).

## Demo video and submission material

`submission/assets/gammadesk-demo.mp4` is a 2.5 minute narrated, captioned
walkthrough recorded against live mainnet with zero funds (silent master kept as
`gammadesk-demo-silent.mp4`). The script is `submission/demo-script.md`, the
evidence tiers are `submission/final-evidence-register.md`.

## Documentation map

| Document | Contents |
|---|---|
| [docs/getting-started.md](docs/getting-started.md) | install, wallet, first workflow, common problems |
| [docs/cli-reference.md](docs/cli-reference.md) | every command and option |
| [docs/configuration.md](docs/configuration.md) | state directory, environment variables, cache windows |
| [docs/services.md](docs/services.md) | registry, manifests, adapters, compatibility tiers |
| [docs/authentication.md](docs/authentication.md) | hotkey identity and btauth/1 signing |
| [docs/gamma-payments.md](docs/gamma-payments.md) | gamma concepts, planning, the execution gate, funded runbook |
| [docs/ledger.md](docs/ledger.md) | receipts, snapshots, reconciliation, exports |
| [docs/architecture.md](docs/architecture.md) | module layout and data flows |
| [docs/security.md](docs/security.md) | protections and residual risks |
| [docs/troubleshooting.md](docs/troubleshooting.md) | known failure modes and fixes |
| [docs/limitations.md](docs/limitations.md) | what is unverified and why |
| [docs/demo-runbook.md](docs/demo-runbook.md) | presenting the product |
| [docs/development/](docs/development/setup.md) | setup and testing |
| [docs/engineering/decisions.md](docs/engineering/decisions.md) | design decisions and rejected alternatives |
| [docs/engineering/verification-summary.md](docs/engineering/verification-summary.md) | audit results and hardening history |

## Hackathon disclosure

GammaDesk was built entirely during the 2026 Bittensor Global Hackathon (Track 2:
Developer Tools and Infrastructure; competition window 27 Nov 2026 to 19 Jan 2027).
Development began from a blank workspace on 2026-12-22 (first development commit
`cd190db`); all application code, tests, fixtures, documentation and the console
were produced inside the competition window. No pre-existing project code was
reused. Research and validation scripts from the first week live outside this
repository. Submission materials are in `submission/`.

Public history note: the initial commit of this repository is a public release
snapshot of the completed hackathon build (GammaDesk 0.1.0, created 2026-12-22).
The full development history, including audits and hardening commits, is retained
privately by the maintainers as a git bundle, so public contributor attribution
reflects the maintaining account (`zynorr`). Commits from this release onward
accumulate normally.

## License

MIT. See [LICENSE](LICENSE).
