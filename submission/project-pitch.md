# GammaDesk — Project Pitch & Go-to-Market

## 10-second explanation

> GammaDesk is a CLI for Bittensor's paid subnet services: it lists the services the chain
> publishes, checks your balance at each one with a signed hotkey request, plans gamma payments
> without spending, and records receipts.

## 30-second explanation

Bittensor now lets subnets publish paid services on-chain — 32 do today — but there is no
consumer tool: btcli gives raw chain reads and every provider has its own conventions.
GammaDesk is the missing client: one command scans the on-chain services registry and validates
manifests, then checks balances at six live subnets with **btauth/1** hotkey signatures, quotes
and safely **plans gamma payments** (dry-run only in this build; a wallet-owner gate guards
execution), and keeps an auditable ledger. Everything except the gated paid leg runs today with
**zero funds**.

## 90-second technical explanation

Bittensor's chain added a `services` registry: subnets publish a manifest (endpoints, pricing, a
gamma/btauth payment block, a balance URL) keyed by their on-chain service hotkey. At our audit
(block 9,775,155) 32 subnets had done so — and consuming them means looping 143 netuid reads,
normalising heterogeneous manifests (3 were HTML, 1 unreachable, 1 partial, 1 list-typed field),
cross-checking publishers, hand-signing btauth/1 requests with per-provider path conventions
(four of six require the hotkey inside the signed query), and managing gamma accounting by hand.

GammaDesk packages that workflow: `gammadesk discover` builds the catalog from the chain and
classifies every manifest honestly; `balance desearch` signs a real btauth/1 request and shows
the server's hotkey echo and USD balance; `gamma quote` returns a live chain quote while
`gamma mint --dry-run` produces the SDK's transaction plan (fee, effects, 5% quote guard,
client-side policy) marked NOT EXECUTED — attempting execution without a wallet-owner
authorization file exits 4. Every call lands in a SQLite ledger separating local receipts,
service-reported costs, balance snapshots and chain funding events, because `gamma_spent` is an
aggregate counter and we say so.

Under the hood: official SDK 11.3.16 (pinned + uv.lock), hardened fetching with connection-level
IP pinning (DNS-rebinding defense), 92 offline + 13 live tests, mutation-checked security fixes,
clean-room wheel builds, and a static console proven safe against hostile manifest strings
(58/58 browser checks). Paid calls and gamma execution are deliberately gated until the wallet
owner authorizes a ≈ $1.78 micro-payment.

## Five-slide deck

**Slide 1 — Problem.** Bittensor's on-chain `services` economy is live (32 subnets publishing
manifests at block 9,775,155) but unconsumed: raw chain reads per netuid, heterogeneous
manifests, per-provider auth conventions, manual gamma ops, no usage record.

**Slide 2 — Solution.** GammaDesk: one wallet-native client for DISCOVER → AUTHENTICATE (btauth/1)
→ PLAN (gamma quotes + dry-run plans + policy + gate) → RECORD (ledger + console).

**Slide 3 — Technical implementation.** Python + bittensor 11.3.16 (pinned/locked); dynamic
registry scan (asyncio + sync fallback); hardened fetcher (HTTPS-only, SSRF guard, NAT64-aware,
pinned-IP transport with SNI/Host preserved); six service adapters behind one interface; SDK
intents for mint/spend planning under `bt.Policy`; exact-scope authorization gate; SQLite
ledger; 92 offline + 13 live tests; ruff/bandit/pip-audit clean; reproducible wheel.

**Slide 4 — Demonstrated impact.** Live, zero funds: 32 services discovered; 31/32 manifests
fetched (27 manifest_ok); 6/6 signed balances HTTP 200 with `signed_hotkey_echo`; live gamma
quote (0.01 TAO → ~1.65 γ); mint/spend dry-run plans; gate refusal (exit 4); ledger with
verification levels + reconciliation; console 58/58 browser checks incl. hostile-XSS dataset.
Honest boundary: mint/spend execution and paid API calls are BLOCKED until owner authorization
(runbook, ≤ 0.0107 TAO ≈ $1.78) — never faked.

**Slide 5 — Adoption & roadmap.** Users: Bittensor developers, AI app builders, multi-service
teams, subnet operators (visibility + consumption). Path: open-source CLI (MIT) → PyPI → provider
communities → adapter recipe + more adapters → funded-gate verification → optional team
console/managed reporting (potential business models, not existing revenue). No partnerships or
endorsements exist today.

## Go-to-market (summary)

- **Primary channel:** GitHub + docs (README quickstart is the onboarding), PyPI distribution
  (`uv tool install`), then Bittensor community forums/Discord and hackathon exposure.
- **Ecosystem pull:** subnet operators benefit when their on-chain manifest is discoverable and
  consumable; invite them to be listed (no endorsement implied).
- **Content:** quickstart guide, an "add an adapter" recipe, demo video, and the evidence
  register for technical buyers.
- **Sustainability (potential, not existing):** OSS core; optional paid team console (multi-hotkey
  budgets, exportable ledgers); enterprise usage reporting; support/integration services.
- **Disclosure:** built entirely during the 2026 Bittensor Global Hackathon (first commit
  2026-12-22); no pre-existing application code; no external funding or partnerships.
