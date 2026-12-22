# Gamma payments — reads, plans, and the funded micro-payment runbook

## What GammaDesk can do today (no funds)

```bash
gammadesk gamma balance                     # oracle, balances, deposits (read-only)
gammadesk gamma balance --netuid 22         # + gamma_enabled + deposit at your hotkey
gammadesk gamma deposits
gammadesk gamma spent --netuid 22           # aggregate counter (NOT per request)
gammadesk gamma quote --netuid 22 --amount-tao 0.01
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --dry-run --daily-cap-gamma 0.5
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --dry-run --service desearch
```

`gamma mint/spend --dry-run` produce an SDK plan (`sub.plan(intent, wallet)`) showing fee,
effects, warnings, violations and the client-side policy, always labelled
**`NOT EXECUTED - DRY RUN`**. Without `--dry-run` the guarded executor runs and **refuses**
(`FinancialAuthorizationRequired`, exit 4) unless the authorization file below exists and
matches the exact scope.

## `bt.Policy` — what it is and is not

`bt.Policy(max_spend_tao=…, max_fee_tao=…, allowed_netuids=[…])` is a **client-side SDK
guardrail**: the executor raises `PolicyError` before signing (`bittensor/executor.py`).
It is **not an on-chain covenant** — the chain only enforces its own rules (netuid validity,
deposit balance, daily cap, one pending spend per subnet, min 0.1 gamma). GammaDesk prints
this distinction in every plan.

## Chain facts used (verified in Phase 2)

- `gamma_enabled` is a subnet hyperparameter (all 32 service subnets: true at audit).
- `MintGamma(netuid, hotkey_ss58, amount_tao, rate_tolerance, daily_spend_cap_gamma)` —
  buys alpha with TAO, burns it, credits gamma to the deposit at `hotkey_ss58`
  (`1 gamma = 1 USD`; a new deposit has no daily cap unless you set `daily_spend_cap_gamma`).
- `SpendGamma(netuid, service_hotkey_ss58, amount_gamma)` — signed by the hotkey, fee 0;
  amount ≥ 0.1 unless it empties the deposit; adds to `gamma_spent`.
- Services credit the hotkey's account "within a few finalized blocks" (Chutes docs).
- TAO/USD oracle by root (`tao_usd_price`), fresh feed required for mint.

## FUNDED MICRO-PAYMENT RUNBOOK (NOT EXECUTED — requires wallet-owner authorization)

Purpose: convert CONDITIONAL GO → GO by verifying the one remaining gate:
mint → spend → service credit → paid call → ledger reconciliation.

| Field | Value |
|---|---|
| Network | Bittensor mainnet (`finney`) |
| Wallet | Owner's wallet; dedicated hotkey (no TAO needed on the hotkey) |
| Step 1 | `gammadesk gamma quote --netuid 22 --amount-tao 0.01` (re-quote immediately before mint) |
| Step 2 | `gammadesk gamma mint --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run` review: expect fee ≈ τ0.000663, `delta_spend_tao` ≈ 0.010664, effects "mint gamma ~1.657 … (fails if quote falls >5%)", ok=true |
| Step 3 | Owner writes the authorization file (below), then (future) executes; this build will refuse until then |
| Step 4 | Read back: `gamma_deposit(22, hotkey) > 0`; `gamma_spent(22, DesearchHK, hotkey)` increases after spend |
| Step 5 | Service credit: `gammadesk balance desearch` → `credited_usd ≈ 0.50` |
| Step 6 | Paid call (future gate): signed `GET https://api.desearch.ai/web?query=<topic>` → 200 with `X-Desearch-Cost-Usd` / `cost_usd` (~$0.001/search) |
| Expected exposure | **0.0107 TAO ≈ $1.78** total committed (0.01 TAO mint + ~0.000664 fee); gamma credit stays spendable at the service |
| Irreversibility | Gamma cannot be burned back to alpha/TAO; spent gamma accrues to subnet alpha holders. Treat as sunk cost. |
| Rollback / recovery | None on-chain; remaining credit can only be spent at the service or moved between deposits (`move_gamma`/`transfer_gamma`/`withdraw_gamma`) |
| Expected chain evidence | mint tx block + extrinsic id; deposit read; spend tx block + extrinsic id; `gamma_spent` delta = 0.5 |
| Expected service evidence | Desearch balance `credited_usd ≥ 0.49` after paid call; ledger row with `cost_source=header|body` |

### Authorization file schema (created ONLY by the wallet owner)

`~/.gammadesk/authorization.json`:

```json
{
  "approved_by": "<your name>",
  "approved_at": "2026-01-05T10:00:00Z",
  "scope": {
    "action": "mint_gamma",
    "netuid": 22,
    "hotkey": "<your hotkey ss58>",
    "amount_tao": "0.01",
    "daily_spend_cap_gamma": "0.5",
    "network": "finney"
  }
}
```

The executor requires an exact match on every scope field; any mismatch refuses the
operation. A CLI flag or config value alone is never sufficient. Delete the file after the
gate to restore the disabled default.

## Unresolved financial risks

- Pricing/oracle movement between quote and mint (the plan's 5% quote-fall guard mitigates).
- Service-side credit delay (documented "few finalized blocks"); balance poll handles it.
- Minimum-spend and one-pending-spend rules (0.1 gamma min; sequential spends).
- No per-request on-chain attribution exists (aggregate counter only) — see `docs/services.md`.
