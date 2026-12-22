# Changelog

## Unreleased

- Manifest-driven gamma balance adapter for 18 additional services verified live with signed
  btauth/1 reads (HTTP 200, hotkey echoed): 24 services total.
- `gammadesk balances [--json]`: batch balance table across every service with a verified adapter.
- Gated `gammadesk call` commands (`call desearch web`, `call chutes chat`): `--dry-run`
  previews, exact-scope `paid_api_call` authorization, ledger receipts. Not executed live.

## 0.1.0

Initial release.

- Bittensor `services` registry discovery with hardened manifest fetching and tolerant
  manifest normalisation.
- Local btauth/1 request signing through the Bittensor SDK (`bittensor==11.3.16`).
- Six service adapters with signed balance reads: Desearch (22), Chutes (64), SayGM (28),
  Engy (53), Hippius (75), Targon (4); model catalogues for Chutes, SayGM and Engy.
- Gamma state reads, mint quotes, dry-run transaction plans and a client-side policy.
  Execution refuses without a wallet-owner authorization file.
- SQLite usage ledger with verification levels, balance snapshots, reconciliation and
  CSV/JSON export.
- CLI and static read-only web console.
- Locked dependency set (`uv.lock`) with offline, security and live read-only test suites.

Financial transaction broadcasting and paid service consumption are disabled and
unverified in this release.
