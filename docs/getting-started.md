# Getting started

This guide takes you from a clean checkout to a signed balance read in about a minute of machine time, without spending anything.

## Requirements

- Linux or WSL2. The Bittensor SDK ships wheels for Linux and macOS only; native Windows is not supported.
- Python 3.11 or newer. The build was developed and tested on Python 3.14.4.
- [uv](https://docs.astral.sh/uv/) for the environment and the lockfile.
- A local Bittensor wallet directory (`~/.bittensor/wallets`). No funds are needed: a fresh hotkey is enough for everything on this page.
- Outbound network access to finney and to the service endpoints you query.

## Install

```bash
git clone https://github.com/zynorr/gammadesk.git
cd gammadesk
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
gammadesk --version
```

For the exact locked dependency set (recommended if you hit resolution trouble):

```bash
uv sync --locked --extra dev
uv run gammadesk --version
```

Expected version line: `gammadesk 0.1.0 (bittensor pin 11.3.16)`.

## Check the environment

```bash
gammadesk doctor --offline
```

The table reports Python, the SDK import and pin, state directory writability, discovered wallets (names only) and whether the financial gate is closed (it should be). Drop `--offline` to also test chain connectivity.

## Wallet

GammaDesk reads wallet and hotkey names from `~/.bittensor/wallets` and loads keys only through the official SDK. If you do not have a wallet yet:

```bash
btcli wallet create          # creates a coldkey and hotkey under ~/.bittensor/wallets
```

Select the pair to use for signing:

```bash
gammadesk wallet list
gammadesk wallet select <wallet> --hotkey <hotkey>
```

The selection is stored in `~/.gammadesk/config.json`. Public addresses are printed; key material is never read into GammaDesk and never logged. If your keyfile is password protected, set `BT_WALLET_PASSWORD` for unattended use.

## First service discovery

```bash
gammadesk discover
```

This makes one chain read per NetUID (143 at the last count) plus one fetch per published manifest, so the first run takes roughly 35 to 60 seconds. The result is cached: the on-chain snapshot for about an hour and manifests for about six hours. `gammadesk services` prints the cached catalog with no network access, and `gammadesk discover --offline` shows the cached snapshot explicitly labelled as not live.

At the 2026-12-22 observation the scan found 32 service entries: 27 manifests normalised cleanly, 1 partially, 3 returned HTML instead of JSON, and 1 host was unreachable. Those numbers move with chain state and provider behaviour; the tool always reports what it saw on the date shown.

## Inspect a service

```bash
gammadesk show desearch
gammadesk show 64 --json
```

`show` prints the on-chain service hotkey, the manifest URL, whether the manifest publisher field matches the on-chain hotkey, the endpoints, the payments block and a few quick commands.

## First signed request (free)

```bash
gammadesk balance desearch
```

This signs a btauth/1 request with your hotkey, sends it to the service's balance endpoint and prints the service's response. A successful call shows `http: 200` and `verification: signed_hotkey_echo`, meaning the server echoed the same hotkey it verified. Fresh hotkeys normally report zeros.

Try another provider with the same command shape:

```bash
gammadesk balance chutes
gammadesk models chutes --limit 10
```

## See what was recorded

```bash
gammadesk ledger
gammadesk ledger --reconcile
```

The ledger records each request GammaDesk made with a verification level and, when the service reports one, the cost. It is a local record; see [ledger.md](ledger.md) for what it does and does not prove.

## What works without funds

| Works with a wallet, no funds | Needs funds |
|---|---|
| `discover`, `services`, `show`, `ledger`, `console export`, `doctor`, `network` (no wallet needed at all) | Gamma mint and spend execution (gated; see gamma-payments.md) |
| `balance <service>`, `balances`, `models <service>` | `call desearch web` / `call chutes chat` execution (gated; needs credit plus an authorization file) |
| `gamma balance`, `deposits`, `spent`, `quote`, and `mint`/`spend` with `--dry-run` | |
| `call ... --dry-run` (prints the request and the authorization scope) | |

## Next steps

- Every command and option: [cli-reference.md](cli-reference.md).
- How manifests and adapters work: [services.md](services.md).
- How signing works: [authentication.md](authentication.md).
- Gamma reads, quotes, plans and the execution gate: [gamma-payments.md](gamma-payments.md).
- If something fails: [troubleshooting.md](troubleshooting.md).
