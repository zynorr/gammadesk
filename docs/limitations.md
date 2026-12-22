# Limitations

What GammaDesk has not done, cannot do, or does not guarantee. This list is intentionally blunt; the README and docs repeat the same points where they are relevant.

## Not demonstrated

- No Gamma mint and no Gamma spend have been executed. No transaction was broadcast.
- No service-side credit from a funded transaction has been observed.
- No paid API call was made (Desearch search, Chutes chat). The 402 insufficient-balance response recorded during testing is a refusal of an unfunded request, not a payment.
- The funded path itself (minting, spending, credit, paid call, funded reconciliation) is verified only up to the pre-broadcast boundary: planning, policy, validation and the gate refusal.

## Service coverage

Discovery sees every registry entry in the current scan. 24 services have a verified balance adapter: six service-specific adapters (Desearch 22, Chutes 64, SayGM 28, Engy 53, Hippius 75, Targon 4) and 18 manifest-verified gamma-balance services (listed in [services.md](services.md)). Paid operations (`desearch.web_search`, `chutes.chat_completions`) are implemented behind the authorization gate; none has been executed live.

On 2026-12-22 scans found 32 and later 33 services, with 27 and 28 manifests normalised cleanly. Counts change with chain state. A manifest declaring a capability is not evidence that the capability works.

## Accounting limits

- Balances and costs are service-reported. The chain does not guarantee them, and GammaDesk cannot verify a provider's accounting.
- `gamma_spent` is an aggregate chain counter keyed by (netuid, service hotkey, hotkey). Per-request on-chain attribution does not exist, and the ledger never claims it.
- Local receipts are records of what GammaDesk sent and observed. They are not chain proofs.
- Reconciliation compares local data only (reported costs against snapshot deltas).

## Security limits

- Connection-level IP pinning removes the check-then-connect window, but the DNS resolver is still trusted for the answer it gives.
- Signed GET requests are not retried automatically; a transient network failure surfaces as an error.
- `bt.Policy` is enforced by the SDK on this machine, not by the chain.
- The console is a static export and trusts the `data.js` produced locally by the CLI.

## Platform and testing

- Linux and WSL2 only. Native Windows is untested because the SDK ships no Windows wheels.
- Tested on Python 3.14.4. The package metadata allows 3.11 and newer; other versions were not run in the final verification.
- At the last full run: 112 offline tests and 13 live read-only tests passed. The financial test marker exists and is deselected by default. The network-heavy paths are exercised by the live suite rather than the offline one.
- Service availability changes. A 200 seen in one test run is a point-in-time fact.

## Scope

GammaDesk is a client. It does not run a subnet, publish manifests, custody keys, host a service, or review what a provider does with your requests. It has no users, revenue or partnerships to report; it is a hackathon release.
