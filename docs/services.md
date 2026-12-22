# Services, pricing, and the accounting model

## What is in the registry

At audit time (block ≈ 9.774M, 21 Dec 2026): **32 service entries** across 143 subnets,
all `gamma_enabled=true`. Manifest health observed: 27 `manifest_ok` (gamma + balance URL),
1 `manifest_partial`, 3 returned HTML instead of JSON, 1 host unreachable. Always re-run
`gammadesk discover --refresh` for current numbers — nothing is hardcoded.

## Validated adapters

| SN | Service | Balance (free, signed) | Models / pricing | Notes |
|---:|---|---|---|---|
| 22 | Desearch | `GET https://api.desearch.ai/desearch/balance` | `pricing.json` — Web Search $0.10/100 searches (≈ $0.001/search); X $0.15/1k posts; Extract $0.50/1k pages | `btauth/1`; balance URL from manifest |
| 64 | Chutes | `GET https://api.chutes.ai/gamma/balance` | `GET https://api.chutes.ai/gamma/models` (signed; USD+TAO per Mtok) | OpenAI-compatible chat at `llm.chutes.ai/v1/chat/completions` (paid, gated) |
| 28 | SayGM | `GET https://api.saygm.com/balance?hotkey=<ss58>` | `GET https://api.saygm.com/v1/models` (public, 65+ models) | sign path **including query** |
| 53 | Engy | `GET https://api.engy.ai/gamma/balance?hotkey=<ss58>` | `GET https://api.engy.ai/v1/models` (public, 13 models) | gamma credit +5% bonus (per manifest) |
| 75 | Hippius | `GET https://api.hippius.com/api/billing/gamma/balance?hotkey=<ss58>` | — | slow (~3 s); rate-limits brand-new hotkeys with `429 new_account_limit` |
| 4 | Targon | `GET https://api.targon.com/tha/v3/me/balance?hotkey=<ss58>` | manifest metadata | old `/v1` returns 410; hub API via manifest |

All six return one balance schema: `{hotkey, credited_usd, used_usd, remaining_usd}` (string
decimals; zero for a fresh hotkey). GammaDesk verifies the echoed `hotkey` equals the signing
identity (`verification: signed_hotkey_echo`).

## Payment model (gamma + btauth/1)

- **Gamma** is a dollar-valued credit (1 gamma = 1 USD) minted by burning a subnet's alpha;
  it lives in deposits keyed `(netuid, hotkey)`; the hotkey `spend_gamma`s at a **service
  hotkey** published on-chain; the service credits the hotkey's account.
- **btauth/1** authenticates every request with the same hotkey (`bt.http_auth.sign`).
- Paid operations are **not executed** in this build. Request previews (path, method, cost
  estimate) are prepared by the adapters; the actual call raises
  `FinancialAuthorizationRequired` with a pointer to `docs/gamma-payments.md`.

## Accounting model — and its honest limits

GammaDesk keeps four *separately labelled* layers:

1. **Local request receipts** (`requests` table): what GammaDesk sent, when, status, latency,
   `cost_usd_reported` if the service reported one (`cost_source` says where from),
   `payment_status`, and `verification` (e.g., `signed_hotkey_echo`, `http_observation`).
2. **Service-reported balance snapshots** (`balance_snapshots`): `credited/used/remaining`
   from each service's balance endpoint at points in time.
3. **On-chain funding events** (`chain_spends`): mint/spend transactions *we* submit —
   recorded with block + extrinsic when they happen (none yet: gate pending).
4. **On-chain aggregates**: `gamma_spent(netuid, service_hotkey, hotkey)` is a **counter**.

**Limits, stated plainly:**
- The chain does **not** expose per-request payment attribution. A local receipt is not an
  on-chain receipt. GammaDesk never claims otherwise (`gammadesk ledger` prints this note).
- Service balance endpoints are authoritative per service and are taken at face value.
- `ledger --reconcile` compares snapshot `used_usd` deltas with the sum of reported costs and
  raises a warning on mismatch; with fewer than two snapshots it warns that reconciliation is
  insufficient.

## Manifest compatibility rules

- HTTPS-only fetch; private/loopback IPs rejected after DNS resolution; every redirect hop
  revalidated; 1 MB cap; 10 s timeout; ≤3 redirects.
- Bodies classified: JSON object → normalized; HTML → `html_not_manifest`; invalid → others;
  failures are records, never crashes. A failed refresh with a cached 200 body falls back to the
  cached body as `manifest_stale_cache` (labelled; retried next refresh).
- `publishers[].hotkey` must match the on-chain service hotkey (`publisher_onchain_match` —
  field-equality check, not a cryptographic signature).
- Manifest-declared endpoints (`balance_url`, …) are re-validated against the same URL policy
  before signed requests are sent.
- Aliases/oddities seen in the wild: UR (SN25) omits balance/btauth fields (partial); Attune
  (SN58) uses a different balance path; Chain Insights (SN134) uses nonstandard keys (pilot);
  OpenRoboto/Terza/Weir manifest URLs are homepages (HTML); SN117 `pricing` is a list (tolerated).
