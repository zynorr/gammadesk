# GammaDesk

**One hotkey for every paid Bittensor service.**

GammaDesk is a wallet-native developer CLI for Bittensor's on-chain **services** economy:
discover services published in the chain's `services` registry, inspect their manifests and
pricing, read your hotkey's USD balances across providers with **btauth/1** signed requests,
quote and *plan* **gamma** payments without broadcasting, and keep an auditable local ledger
of everything.

> Status: **hackathon MVP (2026 Bittensor Global Hackathon, Track 2 — Developer Tools & Infrastructure).**
> Financial execution is intentionally **disabled** in this build (see *What GammaDesk does not claim*
> and `docs/gamma-payments.md`). Everything else runs against live mainnet (finney).

---

## Why GammaDesk exists

Bittensor now has a chain-native service economy: 32 subnets publish service entries in the
on-chain `services` registry (verified at block ~9.77M), each pointing at a machine-readable
manifest with endpoints, payment blocks (gamma + btauth/1) and balance URLs. But consumers have
no tooling: discovery means scripting 143 per-netuid chain reads and fetching heterogeneous
manifests, payment means manually handling gamma mints/deposits/spends, authentication means
hand-building btauth/1 headers per service path convention, and costs are scattered across
response headers, per-service balance endpoints and chain counters.

GammaDesk collapses that into one CLI:

```
DISCOVER → INSPECT → FUND → PAY → AUTHENTICATE → CALL → VERIFY → RECORD
```

## Features

- **Registry discovery** — scans every subnet's `services` storage (143 subnets at the
  21–22 Dec 2026 audit), fetches each manifest with a hardened fetcher (HTTPS-only, DNS/private-IP
  SSRF guard per hop, redirect re-validation, 1 MB cap, 10 s timeout, ETag/Last-Modified), classifies
  failures without crashing (at audit time: 27 `manifest_ok`, 1 `manifest_partial`, 3 HTML,
  1 unreachable), verifies each manifest's publisher *field* against the on-chain service hotkey,
  keeps a last-known-good cached body (served as `manifest_stale_cache` when a refresh fails), and
  caches everything locally.
- **Wallet-native auth** — btauth/1 signing via `bt.http_auth.sign` with the official SDK; keys never
  leave `~/.bittensor`; logs are redacted; golden vectors covered by tests. Service adapters
  validate manifest-declared URLs (HTTPS, public destination) before attaching signed headers.
- **Unified balances** — one balance schema (`credited_usd`, `used_usd`, `remaining_usd`) across six
  verified services: Desearch (22), Chutes (64), SayGM (28), Engy (53), Hippius (75), Targon (4).
- **Model catalogs & pricing** — Chutes gamma model list with USD prices; SayGM/Engy model lists;
  Desearch pricing.json with per-search cost estimate.
- **Gamma reads, quotes, plans** — `gamma_enabled`, deposits, aggregate spend, TAO/USD oracle,
  `quote_mint_gamma`, and SDK `plan()` previews (fee, effects, warnings, violations) under a
  client-side `bt.Policy`. **No transaction is ever broadcast by this build.**
- **Auditable ledger** — SQLite receipts with explicit verification levels. Local receipts,
  service-reported costs, balance snapshots and chain funding events are separate, honestly
  labelled layers (chain `gamma_spent` is an aggregate counter — never a per-request record).
- **Static read-only console** — `gammadesk console export` emits `data.js` consumed by `web/console/`.
  No wallet, no signing, no payments in the browser.

## Supported services (validated)

| SN | Service | Balance (signed) | Models/pricing | Paid ops |
|---:|---|---|---|---|
| 22 | Desearch | ✅ `/desearch/balance` (200, hotkey echo) | pricing.json | gated |
| 64 | Chutes | ✅ `/gamma/balance` | `/gamma/models` (USD+TAO) | gated |
| 28 | SayGM | ✅ `/balance?hotkey=` (signed query) | `/v1/models` | gated |
| 53 | Engy | ✅ `/gamma/balance?hotkey=` | `/v1/models` | gated |
| 75 | Hippius | ✅ `/api/billing/gamma/balance?hotkey=` | — | gated |
| 4 | Targon | ✅ `/tha/v3/me/balance?hotkey=` | manifest metadata | gated |

Other registry services are discoverable and shown in the catalog; unsupported ones are classified
with explicit reasons instead of crashing.

## Demo video

`submission/assets/gammadesk-demo.mp4` — ~2½-minute **narrated, captioned** 1080p walkthrough (real
terminal capture + real console in Chromium, zero funds, paid gate closed; silent master kept as
`gammadesk-demo-silent.mp4`). Narration script and claims checklist: `submission/demo-script.md`.
Evidence tiers: `submission/final-evidence-register.md`.

## Screens (real browser captures, 1440px)

**Services Explorer**
![Services Explorer](docs/screenshots/services-1440.png)

**Service detail**
![Service detail](docs/screenshots/detail-1440.png)

**Usage ledger**
![Usage ledger](docs/screenshots/ledger-1440.png)

**Gamma overview**
![Gamma overview](docs/screenshots/gamma-1440.png)

Console data note: `web/console/data.js` is a cached snapshot (block 9,774,655, scanned
2026-12-22 00:45 UTC) and the UI labels it "cached snapshot · NOT live". Re-export from your own
machine with `gammadesk console export --out web/console`.

## Requirements

- Linux or WSL2 (the Bittensor SDK does not support native Windows wheels)
- Python 3.11+ (validated on 3.14.4)
- `bittensor==11.3.16` (pinned; installed automatically)
- A local Bittensor wallet (`~/.bittensor/wallets`) — `btcli wallet create` for testing
- Network access to finney and the service endpoints you query

## Installation

```bash
git clone <repo> && cd gammadesk
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[dev]"
gammadesk --version
```

or, as a tool (once packaged): `uv tool install gammadesk`.

Reproducible install with the committed `uv.lock`:

```bash
uv sync --locked --extra dev
```


## Quickstart (zero funds)

**Before you start.** Everything in this section runs without funds.

- Linux/WSL2 only (the Bittensor SDK ships no native Windows wheels).
- No wallet yet? Create one with `btcli wallet create` — a fresh hotkey is fine.
  `discover`, `services`, `show`, `ledger` and the console need no wallet at all; `balance`,
  `models <svc>` and `gamma …` need a selected hotkey (`gammadesk wallet select`).
- The first `gammadesk discover` takes roughly 35–60 s (one chain read per NetUID plus ~32
  manifest fetches). Afterwards the catalog is cached (~1 h on-chain snapshot, 6 h manifests)
  and `gammadesk services` is instant/offline.
- TAO is only needed for the separately authorized paid leg — see `docs/gamma-payments.md`.

```bash
gammadesk doctor --offline        # environment + SDK pin + state dirs
gammadesk wallet list             # local wallets (names only)
gammadesk wallet select <wallet> --hotkey <hotkey>
gammadesk discover                # live on-chain registry + manifests (cached ~1h/6h)
gammadesk services                # cached service catalog (offline)
gammadesk show desearch           # identity, endpoints, payments, quick commands
gammadesk balance desearch        # real btauth/1 signed request (free)
gammadesk balance chutes
gammadesk models chutes           # signed gamma model catalog with USD prices
gammadesk gamma balance           # oracle, balances, deposits (read-only)
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run --daily-cap-gamma 0.5
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --dry-run --service desearch
gammadesk ledger                  # local receipts (verification levels shown)
gammadesk ledger --reconcile
```

## CLI reference

```
gammadesk [--version]
gammadesk doctor [--offline]
gammadesk network
gammadesk wallet list [--json] | wallet select <wallet> --hotkey <hotkey>
gammadesk discover [--refresh] [--offline] [--no-names] [--json]
gammadesk services [--json]
gammadesk show <netuid|name> [--json]
gammadesk balance <service> [--json]
gammadesk models <service> [--limit N] [--json]
gammadesk gamma balance [--netuid N] [--json]
gammadesk gamma deposits [--json]
gammadesk gamma spent --netuid N [--service-hotkey SS58] [--json]
gammadesk gamma quote --netuid N --amount-tao X [--json]
gammadesk gamma mint  --netuid N --amount-tao X [--daily-cap-gamma G] [--max-spend-tao T] [--dry-run] [--json]
gammadesk gamma spend --netuid N --amount-gamma G [--service NAME] [--service-hotkey SS58] [--max-spend-tao T] [--dry-run] [--json]
gammadesk ledger [--service S] [--limit N] [--export csv|json] [--out PATH] [--reconcile] [--json]
gammadesk console export [--out DIR]
```

Exit codes: `0` ok · `2` validation · `3` network/chain/service · `4` financial authorization
required · `5` security violation · `1` unexpected.

## Architecture

```
src/gammadesk/
├── config.py          paths & settings (~/.gammadesk, env overrides)
├── net.py             PinnedIPTransport: connect to the validated IP, keep hostname for TLS/Host
├── registry/          scanner (async + sync fallback), fetcher (SSRF-hardened),
│                      normalizer (verification classes), cache, models
├── wallet/            manager (names only), identity (SS58), signer (btauth/1), safety (gate)
├── gamma/             reader (chain state), quotes, planner (dry-run), policy, executor (guarded)
├── services/          base adapter (signed GET + ledger) + per-service adapters:
│                      desearch, chutes, saygm, engy, hippius, targon + registry
├── ledger/            sqlite database, recorder, reconciliation, export
├── cli/               typer commands, rich formatting, console export
└── utils/             errors (exit codes), logging (redaction), validation
```

State lives in `~/.gammadesk/` (`GAMMADESK_HOME` to override): `config.json`, `cache/registry.json`,
`cache/normalized.json`, `cache/manifests/`, `ledger.db`. The optional
`authorization.json` appears only if a wallet owner deliberately authorizes a real transaction.

See `docs/architecture.md`, `docs/security.md`, `docs/services.md`, `docs/gamma-payments.md`,
`docs/quickstart.md`, `docs/demo-runbook.md`, `docs/engineering-decisions.md`, and
`docs/verification-summary.md` (concise record of the independent audits; full audit reports
are retained in the project's private development archive).
## Security model

- **Keys never leave your machine.** GammaDesk only loads wallets through the Bittensor SDK from
  `~/.bittensor`; it never prints, stores, copies or transmits key material. Logs redact signatures
  and credentials.
- **SSRF-hardened manifest fetching + pinned connections** — HTTPS only; DNS resolution checked
  and private/loopback/link-local IPs rejected (each redirect re-validated); response cap 1 MB;
  timeout 10 s; ≤3 hops. Connections are **pinned to the validated IP** with the hostname kept
  as TLS SNI/cert name and Host header (`gammadesk/net.py`), closing the DNS-rebinding window.
- **Manifest-declared URLs are validated before use** — service adapters run the same URL-safety
  policy on `balance_url` and other manifest endpoints before attaching btauth/1-signed headers
  (a malicious manifest cannot redirect signed requests to localhost/private hosts; exit code 5).
- **Manifests are untrusted input** — the manifest `publishers[].hotkey` **field** is compared for
  equality with the on-chain `services` hotkey (an integrity cross-check, *not* a cryptographic
  signature over manifest contents); malformed/hostile manifests become classified records, never
  crashes; Rich output escapes all manifest-derived strings.
- **No automatic financial anything** — planning is dry-run; broadcasting requires a matching
  wallet-owner authorization file (absent by default). `bt.Policy` caps are client-side and are
  documented as such.

## What GammaDesk does not claim

- Local request receipts are **not** on-chain per-request receipts. `gamma_spent` is an aggregate
  counter keyed by (netuid, service hotkey, hotkey); there is no per-request chain attribution.
- `bt.Policy` is a **client-side** SDK guardrail enforced before signing, not an on-chain covenant.
- Cached service catalogs are **not live** results; `last_checked`/`scanned_at` are always shown.
- Service-reported costs are **not independently guaranteed** by the chain.
- Paid functionality is **not production-ready** in this build: it is deliberately disabled and
  marked unverified until the separately authorized funded gate passes (see `docs/gamma-payments.md`).

## Limitations (known)

- Windows native is unsupported by the Bittensor SDK; use WSL2/Linux.
- Manifest schema v1 is informal: 3 of 32 URLs return HTML and 1 was unreachable at audit time;
  those services are classified, not usable.
- Balance endpoints are service-authoritative; some are slow (Hippius ~3 s).
- `gamma mint/spend` are plan-only until the funded gate is authorized.
- The console is a static export, not a hosted app.

## Roadmap

1. Funded micro-payment gate (mint → spend → service credit → paid call → ledger reconciliation)
   per `docs/gamma-payments.md`, then enable guarded execution for authorized users.
2. Paid-call adapters behind the same gate (Desearch `/web`, Chutes `/v1/chat/completions`).
3. Console hosting + richer service health history.
4. Additional adapters (Trishool, Vidaio, …) driven purely by manifests.

## Testing

```bash
pytest                       # unit + integration + security (offline)
RUN_LIVE=1 pytest -m live    # live finney + service endpoints (zero funds required)
```

## Hackathon disclosure

GammaDesk was built entirely during the **2026 Bittensor Global Hackathon** (Track 2 — Developer
Tools & Infrastructure; competition window 27 Nov 2026 – 19 Jan 2027). Development began from a
blank workspace on 2026-12-22 (first development commit `cd190db`); all application code, tests,
fixtures, documentation and the console were produced inside the competition window — no
pre-existing project code was reused. Research/validation scripts from the first week live
outside this repository. Submission materials are in `submission/` (final evidence register,
project overview, pitch, demo script, judge Q&A, ScreenCLI report, checklist).

**Public history note.** This repository's initial commit is a public release snapshot of the
completed hackathon build (GammaDesk 0.1.0, created 2026-12-22). The full development history —
the phased implementation, independent code and security audits, hardening, and remediation
commits — is retained privately by the maintainers as a git bundle. The snapshot exists so that
public contributor attribution reflects the maintaining account (`zynorr`); commits made from
this release onward accumulate normally.

## License

MIT — see `LICENSE`.


