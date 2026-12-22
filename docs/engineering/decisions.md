# Design decisions

Choices that materially affect maintenance. Routine structure is in
[architecture.md](../architecture.md).

1. **The SDK is pinned exactly (`bittensor==11.3.16`).** GammaDesk uses the v11
   surface (`sub.plan`, `bt.Policy`, `bt.http_auth.sign`, the `services` storage and
   gamma reads). Docs can describe later additions, so check call sites against the
   installed package before any SDK bump and run the live suite with it.
2. **The registry is scanned dynamically.** NetUID sets, names, manifest URLs and
   verification results come from the chain on every `discover`; nothing is baked in
   as constants. Cached snapshots carry `scanned_at` and a NOT live label.
3. **Manifest normalisation is tolerant and classifies before it parses.** Real
   manifests deviate: one lists `pricing` as an array, another omits balance and
   btauth fields, some serve HTML. The normaliser never raises and emits a
   verification class per record.
4. **Last-known-good fallback is its own class (`manifest_stale_cache`).** Cached
   manifest data is served with a label, never as fresh; the next refresh retries live.
5. **SSRF policy is strict and applied twice.** Registry fetches validate every hop,
   and adapters re-validate manifest-declared URLs before attaching btauth/1 headers,
   because a manifest is untrusted input. NAT64 well-known addresses are unwrapped
   (WSL DNS64); transient DNS failures are retried only for `dns_fail` markers.
6. **Outbound HTTP pins the resolved IP (`net.py`).** One resolution per hop, private
   answers rejected, connection to the validated IP literal with the hostname kept as
   TLS SNI, certificate name and `Host` header. Redirect hops are re-pinned and
   keep-alive pooling is off for these clients. The DNS resolver itself is trusted.
7. **Per-subnet adapters, not a universal request format.** A shared base class holds
   signing, HTTP, ledger recording and the hotkey echo check; each adapter owns its
   provider's conventions (`?hotkey=` inside the signed path for SayGM, Engy, Hippius
   and Targon; signed versus public catalogues).
8. **`bt.Policy` is a client-side guardrail.** The SDK executor enforces it before
   signing; the chain does not. CLI help, plan output and docs say so.
9. **Financial execution needs an exact-scope wallet-owner authorization file.** Every
   scope key is compared as a string with no tolerance; anything else refuses with
   exit code 4. The CLI never creates the file.
10. **The ledger keeps layers apart.** `gamma_spent` on chain is an aggregate counter
    per (netuid, service hotkey, hotkey); local receipts, service-reported costs,
    balance snapshots and chain funding events live in separate tables with their own
    verification labels. Reconciliation compares local data only.
11. **No automatic retries on signed or paid requests.** The only retry is the bounded
    DNS validation retry in the manifest fetcher (read-only, idempotent).
