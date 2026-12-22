# GammaDesk — Project Overview (HackQuest submission)

**Project name:** GammaDesk
**Tagline (vision):** One hotkey for every paid Bittensor service.
**Precision line:** A wallet-native developer client for discovering Bittensor's on-chain paid
services, authenticating with btauth/1, planning Gamma payment operations and recording usage.
**Track:** Track 2 — Developer Tools & Infrastructure
**Repository:** see submitted GitHub URL · **License:** MIT

## The problem

Bittensor's chain now has a services economy: subnets publish entries in the on-chain `services`
registry pointing at manifests (endpoints, gamma/btauth payment block, balance URL). At our audit
(2026-12-22, block 9,775,155) **32 subnets** had done so. Consuming them means looping 143 chain
reads, fetching and normalising heterogeneous manifests (3 were HTML, 1 unreachable, 1 partial,
1 list-typed field), cross-checking publisher identities, hand-signing btauth/1 requests with
per-provider path conventions, managing gamma deposits/spends, and inventing bookkeeping.
btcli exposes raw chain reads and gamma commands but no manifest, balance or ledger layer; each
provider's console serves only itself.

## The solution

GammaDesk is one CLI + a static read-only console that make the consumer workflow reusable:

- **Discover** — dynamic scan of the on-chain `services` registry, hardened manifest fetching
  (HTTPS-only, SSRF guard, connection-level IP pinning), classification-first normalisation,
  publisher cross-check, cached snapshots always labelled.
- **Authenticate** — btauth/1 signed requests via the official SDK with a local hotkey; six
  live service balance integrations verified (HTTP 200 + hotkey echo).
- **Plan payments** — gamma reads, live mint quotes, SDK dry-run transaction plans with fees,
  effects, 5% quote guard and client-side policy; an execution gate that fails closed (exit 4)
  without a wallet-owner authorization file.
- **Record** — SQLite ledger separating local receipts, service-reported costs, balance
  snapshots and chain funding events; reconciliation and CSV/JSON export; chain `gamma_spent`
  is an aggregate counter and is labelled as such.

## What is demonstrated (live, zero funds)

32 services discovered · 31/32 manifests fetched · 27 manifest_ok classified · 6/6 signed
balance reads with server-verified hotkey echo · live gamma quote · mint/spend dry-run plans ·
gate refusal (exit 4) · ledger + reconciliation · 58/58 browser checks incl. hostile-data XSS
suite · 92 offline + 13 live tests · reproducible `uv.lock` build & clean-room install.

## What is NOT demonstrated (honest boundary)

Gamma mint/spend execution, service-side credit and paid API calls are **blocked by design**:
they require the wallet owner's authorization file (runbook in docs/gamma-payments.md, maximum
exposure ≈ 0.0107 TAO ≈ $1.78). No paid request was made; no transaction was broadcast.

## Try it (60 seconds, zero funds)

See README Quickstart: `gammadesk doctor --offline` → `gammadesk discover` → `gammadesk show
desearch` → `gammadesk balance desearch` → `gammadesk gamma quote --netuid 22 --amount-tao 0.01`
→ `gammadesk gamma mint ... --dry-run` → `gammadesk ledger` → `gammadesk console export`.

## Stack

Python 3.11+ (tested 3.14.4), `bittensor==11.3.16` pinned + `uv.lock`, Typer + Rich, httpx with
`PinnedIPTransport`, pydantic, SQLite, static HTML/JS console, pytest (92 offline / 13 live),
ruff, bandit, pip-audit, coverage 64%.

## Development disclosure (hackathon rule)

This project was created entirely during the 2026 Bittensor Global Hackathon. First commit
`cd190db` on 2026-12-22; all code, tests, docs, fixtures and the console were produced within
the competition window (27 Nov 2026 – 19 Jan 2027). No pre-existing application code was reused;
research/validation artifacts from the first week live outside the repository. See the README
"Hackathon disclosure" section.

## Documentation map

README (overview, quickstart, CLI, security model, limitations) · docs/architecture.md ·
docs/security.md · docs/services.md · docs/gamma-payments.md · docs/quickstart.md ·
docs/demo-runbook.md · docs/engineering-decisions.md · docs/verification-summary.md
(concise audit record) · private-dev-archive/ (full independent audit trail + product review,
retained outside this repo) · submission/
(evidence register, pitch, demo script, judge Q&A).
