# Architecture

GammaDesk is a Python package with a Typer CLI, a small HTTP layer and one SQLite file. There is no server component and no key custody. This page describes how the code is organised and why.

## Overview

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

    SCAN --> REG
    SCAN --> FETCH
    FETCH --> MAN
    FETCH --> NORM
    NORM --> CAT

    CAT --> ADAPT
    CAT --> GAM
    CAT --> CLI

    ADAPT --> SIGN
    SIGN -->|"btauth/1 signed GET"| SVC
    ADAPT --> LED
    GAM --> GSTATE
    GAM -->|"dry-run plans only"| CLI
    LED --> CLI
    CLI --> CON
```

## Layout

```
src/gammadesk/
  config.py            state paths, config.json, env precedence
  net.py               PinnedIPTransport: resolve once, validate, connect to the pinned IP
  registry/
    scanner.py         on-chain scan (async first, sync fallback), manifest refresh, discover flow
    fetcher.py         hardened HTTP fetch (HTTPS only, redirect re-hops, size cap, DNS retry)
    normalizer.py      manifest classification and normalisation
    cache.py           snapshot, normalised catalog, raw manifest cache
    models.py          pydantic models and verification classes
    security.py        URL safety helper shared with tests
  services/
    base.py            adapter base: signed GET, URL re-validation, ledger recording, echo check
    registry.py        adapter lookup by NetUID or name
    desearch.py chutes.py saygm.py engy.py hippius.py targon.py
  wallet/
    manager.py         wallet/hotkey name listing and selection (never key material)
    identity.py        loads bt.Wallet, exposes public addresses only
    signer.py          btauth/1 header wrapper around bt.http_auth.sign
    safety.py          exact-scope financial authorization gate
  gamma/
    reader.py          chain reads (deposits, balances, spent, oracle, hyperparameters)
    quotes.py          quote_mint_gamma wrapper with Decimal parsing
    planner.py         plan() previews for MintGamma and SpendGamma under bt.Policy
    policy.py          policy construction and description
    executor.py        guarded execution; unreachable without authorization
  ledger/
    database.py        sqlite schema and queries
    recorder.py        request, spend and snapshot recording
    reconciliation.py  reported cost vs snapshot delta comparison
    export.py          CSV and JSON export
  cli/
    commands.py        app assembly; cmd_*.py per topic group
    formatting.py      Rich tables and panels; escapes untrusted strings
    console_export.py  builds data.js for web/console
  utils/
    errors.py          error hierarchy and exit codes
    logging.py         logging with redaction filter
    validation.py      SS58 checksum, NetUID, Decimal, URL safety
web/console/           static read-only console (index.html, app.js, app_part2.js, styles.css, data.js)
```

## Data flows

**Discovery** (`gammadesk discover`): `scanner` enumerates subnets via `subnets.all()`, reads `services` per NetUID (concurrent async reads, sequential fallback), fetches manifests through `fetcher`, normalises them and writes the snapshot and catalog into `cache/`. A stale snapshot (over one hour) is refreshed automatically; `--offline` reads the cache only and labels it.

**Signed balance** (`gammadesk balance desearch`): the CLI resolves the service in the cached catalog, builds the adapter, calls `balance()`. The base class validates the manifest URL, signs the exact path with the selected hotkey, sends the GET through `PinnedIPTransport`, parses the response, compares the echoed hotkey and records a `requests` row plus a `balance_snapshots` row.

**Gamma planning** (`gammadesk gamma mint|spend --dry-run`): validations run first (NetUID, SS58, decimals, minimum spend, registry hotkey match), then `planner` calls `sub.plan(intent, wallet)` on a Subtensor bound to a `bt.Policy`. The `Plan` is rendered as a preview; nothing is submitted.

**Ledger**: every network call made through the adapter base or fetcher helpers lands in SQLite with a verification label. Exports read the same database. Reconciliation compares local cost sums with snapshot deltas.

**Console**: `console export` writes `data.js` (cached catalog plus ledger export) into `web/console`; the page is static HTML and JavaScript with no wallet code.

## Trust boundaries

- Chain reads and wallet loading go through the official SDK (`bittensor==11.3.16`).
- Manifest URLs and their declared endpoints are untrusted input: fetched with the hardened fetcher, normalised without raising, re-validated again before any adapter attaches signed headers to them.
- The financial boundary is `wallet/safety.py`: execution requires an exact-scope authorization file that only the wallet owner can create.
- Nothing in the package reads private keys except the SDK's signer path, and signatures are redacted from logs.
