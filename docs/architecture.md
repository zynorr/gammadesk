# Architecture

GammaDesk is a modular Python CLI over the Bittensor SDK v11 (`bittensor==11.3.16`).
The CLI is the primary product; the static console is a read-only export.

## Layers

```
CLI (typer + rich)
  ├── registry: discover / services / show
  ├── services: balance / models  (adapter per subnet)
  ├── gamma:    balance / deposits / spent / quote / mint --dry-run / spend --dry-run
  └── ledger:   ledger / export / reconcile  +  console export
```

### registry/
- `scanner.py` — `scan_registry()`: async-first scan of the on-chain `services` storage
  across all 143 netuids (12-way concurrency), subnet-name lookups for service netuids,
  TAO/USD oracle; sequential sync fallback. `refresh_manifests()` fetches every manifest
  with a 6h freshness window, conditional requests (ETag/Last-Modified) and 8-way
  concurrency. `discover()` orchestrates: live scan when cache missing/stale (>1h) or
  `--refresh`, otherwise cached snapshot (always labelled cached).
- `fetcher.py` — `HttpFetcher`: HTTPS-only, revalidates every redirect hop, DNS-resolves and
  rejects private/loopback/link-local destinations, 1 MB body cap, 10 s timeout, ≤3 redirects.
  All fetches go through `PinnedIPTransport` (`gammadesk/net.py`): the hostname is resolved and
  validated once, the connection goes to the pinned IP literal, and the real hostname is kept
  for TLS SNI/certificate verification and the `Host` header (DNS-rebinding defense).
- `normalizer.py` — classification-first normalization. Every manifest becomes a
  `NormalizedService` with an explicit verification class (`manifest_ok`, `manifest_partial`,
  `manifest_stale_cache`, `html_not_manifest`, `unparseable_not_json`, `json_not_object`,
  `rejected_oversize`, `unreachable`), publisher-field equality check against the on-chain hotkey,
  URL safety issues, category guess, endpoints/payments extraction. Never raises on hostile input.
- `cache.py` — `~/.gammadesk/cache/`: `registry.json` (snapshot), `normalized.json`
  (catalog), `manifests/<netuid>.json` (raw + etag), `meta.json`.

**Last-known-good fallback:** when a manifest refresh fails (fetch error or non-200) and a cached
200 body for the same URL exists, the cached body is re-normalized and labelled
`manifest_stale_cache` (`error = stale_cache_fallback:<reason>`) instead of degrading the entry to
`unreachable`. The label is never presented as fresh data; the next refresh retries the live fetch.

### wallet/
- `manager.py` — lists wallet directories and hotkey **names** only (`~/.bittensor/wallets`);
  selection persisted in `~/.gammadesk/config.json`.
- `identity.py` — loads `bt.Wallet` through the SDK; exposes public SS58 addresses only.
- `signer.py` — `bt.http_auth.sign` wrapper (btauth/1). Signs exact method + path(+query) + body.
- `safety.py` — financial authorization gate (`~/.gammadesk/authorization.json`), absent by default.

### gamma/
- `reader.py` — `gamma_enabled`, `gamma_deposit`, `gamma_spent` (aggregate!), `gamma_balances`,
  `gamma_deposits`, `tao_usd_price`, block.
- `quotes.py` — `quote_mint_gamma` wrapper → `GammaQuote` (Decimal-safe parsing).
- `planner.py` — validations + `sub.plan(intent, wallet)` previews for `MintGamma`/`SpendGamma`
  under a `bt.Policy` (`max_spend_tao`, `allowed_netuids`). Service hotkey verified against the
  registry snapshot before planning a spend. **Nothing is submitted.**
- `policy.py` — builds `bt.Policy` and documents that it is a client-side guardrail.
- `executor.py` — guarded execution: refuses unless the authorization file's scope matches the
  exact operation. Disabled in this build.

### services/
One adapter per subnet behind `BaseServiceAdapter`:
`balance()` (generic, manifest-driven balance URL + per-adapter query-string rule),
`models()`, `_signed_get`/`_public_get` (both ledger-recorded; both call
`ensure_safe_service_url()` — HTTPS + public-destination validation — before any request, and
both use the pinned transport from `gammadesk/net.py`),
paid-call methods that raise `FinancialAuthorizationRequired` in this build.

| adapter | netuid | balance path | hotkey query? | models |
|---|---:|---|:-:|---|
| desearch | 22 | `/desearch/balance` | no | pricing.json (unit cost) |
| chutes | 64 | `/gamma/balance` | no | `/gamma/models` (signed, USD+TAO) |
| saygm | 28 | `/balance` | yes (signed incl. query) | `/v1/models` (public) |
| engy | 53 | `/gamma/balance` | yes | `/v1/models` (public) |
| hippius | 75 | `/api/billing/gamma/balance` | yes | — |
| targon | 4 | `/tha/v3/me/balance` | yes | — |

### ledger/
SQLite (`~/.gammadesk/ledger.db`) with three tables: `requests` (id UUID PK, idempotent),
`chain_spends` (funding events), `balance_snapshots`. `reconciliation.py` compares
service-reported costs with snapshot `used_usd` deltas. `export.py` writes CSV/JSON.
See `docs/services.md` for the accounting model and its limits.

### cli/
Typer app (`gammadesk`), Rich formatting, stable exit codes, `--json` on data commands,
no stack traces for expected errors. `console export` writes `web/console/data.js`.

## Data flow (discover)

```
finney `services` (143 reads) ──► snapshot (registry.json)
        │
        └─ entries (32) ──► hardened fetch (manifests/*.json)
                               └─ normalize ──► normalized.json ──► CLI tables / console data
```

## Boundaries

- No server components, no key custody, no telemetry.
- The console is static HTML/JS over exported JSON — read-only, no wallet.
