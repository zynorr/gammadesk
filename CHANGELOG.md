# Changelog

## 0.1.0 (2026-12-22)

Initial public release snapshot of the hackathon build. The public history begins at this commit; the full development history, including audits and hardening commits, is retained privately by the maintainers.

Included in this release:

- On-chain `services` registry discovery across all subnets, with hardened manifest fetching (HTTPS only, SSRF guard, connection-level IP pinning) and classification-first normalisation.
- Local btauth/1 signing through the official Bittensor SDK (pinned `bittensor==11.3.16`).
- Six service adapters with verified signed balance reads: Desearch (22), Chutes (64), SayGM (28), Engy (53), Hippius (75), Targon (4); model catalogues for Chutes, SayGM and Engy.
- Gamma reads, quotes, SDK dry-run plans and a client-side policy; execution gate that refuses without a wallet-owner authorization file (exit code 4).
- SQLite usage ledger with verification levels, reconciliation and CSV/JSON export; static read-only web console via `gammadesk console export`.
- Offline suite (92 tests), live read-only suite (13 tests), ruff/bandit/pip-audit clean, committed `uv.lock` with verified clean-room builds.

Patch commits on this repository after the snapshot:

- `f44e1ab` Add synthesized narration to the demo video; silent master kept.
- Documentation overhaul: new README, CONTRIBUTING, SECURITY, getting started guide, CLI reference and split topical guides under `docs/`.
