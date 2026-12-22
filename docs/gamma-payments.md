# Gamma payments

Gamma is a subnet's dollar-denominated service credit on Bittensor. This guide covers what GammaDesk reads, what it can plan, what it refuses, and the funded runbook that has not been executed. The SDK calls are verified against `bittensor==11.3.16`; the on-chain semantics follow the official Gamma guide (https://www.bittensor.com/docs/guides/gamma).

## Concepts (from the official guide)

- One gamma equals one US dollar of credit. A coldkey mints a subnet's gamma by burning that subnet's alpha, bought with TAO or taken from stake; the chain values the burn at the lower of the gamma price and the spot price.
- Gamma lives in deposits keyed by (netuid, hotkey). The deposit's hotkey signs service requests (btauth/1) and spends gamma at a service hotkey published on chain; the service credits that hotkey's account.
- A spend is at least 0.1 gamma unless it empties the deposit, pays no chain fee, and one spend per hotkey and subnet can be pending at a time.
- Gamma is not redeemable. Dissolving a subnet destroys its gamma. Treat any spend as irreversible.
- `gamma_spent` is a chain counter per (netuid, service hotkey, hotkey). It is not a per-request record.

## What GammaDesk can do today

Read-only operations, all runnable with zero funds:

```bash
gammadesk gamma balance --netuid 22     # oracle, balances, deposits, gamma_enabled
gammadesk gamma deposits
gammadesk gamma spent --netuid 22       # aggregate chain counter
gammadesk gamma quote --netuid 22 --amount-tao 0.01
```

Planning operations, dry runs only:

```bash
gammadesk gamma mint  --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run
gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run
```

A plan is produced by the SDK's `sub.plan(intent, wallet)` on `bt.MintGamma` or `bt.SpendGamma`. It shows the fee, the effects string, warnings, violations and the policy that was applied, and is labelled `NOT EXECUTED - DRY RUN`. Spend planning first resolves the service hotkey from the cached registry and refuses a hotkey that does not match the on-chain entry.

Inputs are validated before planning: NetUID range (root excluded), SS58 checksums, positive decimals, and the 0.1 gamma minimum for spends.

## Client-side policy

Plans run under `bt.Policy(max_spend_tao=..., allowed_netuids=[...])`. The SDK enforces the policy in its executor before signing. It is a guardrail on this machine, not an on-chain limit, and the CLI prints that reminder under every plan.

## The execution gate

Broadcasting is disabled by default. `gamma mint` and `gamma spend` without `--dry-run` invoke the guarded executor, which refuses with exit code 4 and prints "Financial execution is disabled in this build. No transaction was broadcast." unless `~/.gammadesk/authorization.json` exists and its `scope` matches the exact operation. Matching is a strict string comparison over every scope key; there is no numeric tolerance. The CLI never creates the file. Schema and scope examples: [configuration.md](configuration.md).

## What has NOT been demonstrated

- No Gamma mint has been executed. No Gamma spend has been executed. No service-side credit from a funded transaction was observed.
- No paid service call was made with Gamma credit (Desearch search or Chutes inference). A 402 insufficient-balance response seen during testing is the service refusing an unfunded request, not a payment.
- Quotes and plans are not payments. The ledger does not contain chain funding events because none were submitted.

## Funded micro-payment runbook (prepared, NOT executed)

Purpose: convert the dry-run boundary into live evidence with a minimal, reviewable spend.

| Field | Value |
|---|---|
| Network | Bittensor mainnet (`finney`) |
| Wallet | Owner's wallet; dedicated hotkey |
| Step 1 | `gammadesk gamma quote --netuid 22 --amount-tao 0.01` (re-quote right before minting) |
| Step 2 | `gammadesk gamma mint --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run`. Expect fee around 0.00066 TAO, effects "mint gamma ... (fails if the quote falls >5.00%)", plan ok |
| Step 3 | Owner writes `authorization.json` (mint scope) after reviewing the plan |
| Step 4 | Execute the mint; read `gamma_deposit(22, hotkey)` back |
| Step 5 | Authorize a 0.5 gamma spend at Desearch's service hotkey `5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP`; execute; `gamma_spent` should increase by 0.5 |
| Step 6 | Poll `gammadesk balance desearch`: `credited_usd` should rise to about 0.50 |
| Step 7 | One paid call: `gammadesk call desearch web --query "<topic>" --max-cost-usd 0.05 --dry-run`, then the same command without `--dry-run` once the `paid_api_call` scope is in `authorization.json`; expect 200 and a cost in the response body |
| Expected exposure | About 0.0107 TAO (0.01 mint plus roughly 0.00066 fee), roughly 1.78 USD at the quoted price at the time of writing. The gamma credit remains spendable at the service |
| Rollback | None on chain. Gamma cannot be converted back to alpha or TAO. Remaining credit can only be spent at the service or moved between deposits |
| Expected evidence | Mint and spend transaction references; deposit and `gamma_spent` reads; service balance delta; ledger rows |

The paid-call gate uses the same authorization file with its own scope: `action=paid_api_call`, `operation` (`desearch.web_search` or `chutes.chat_completions`), `netuid`, `service_hotkey`, `hotkey`, `max_cost_usd`, `network`. Without it the call is refused with exit code 4 and "No paid request was sent.".

Until the owner authorizes this runbook, the honest status is: planned, not proven.
