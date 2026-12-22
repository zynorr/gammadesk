# Demo runbook

The submission video is `submission/assets/gammadesk-demo.mp4` (2 minutes 31 seconds, 1920x1080, narrated and captioned; silent master `gammadesk-demo-silent.mp4`). Live narration script and timings: `submission/demo-script.md`. This page is the live checklist if you present from a terminal instead.

## Setup

- WSL2 shell, venv installed (`uv pip install -e ".[dev]"`), wallet selected.
- A clean state directory is optional: `export GAMMADESK_HOME=/tmp/gd_demo`.
- `gammadesk console export --out web/console` before opening the console; serve it with `python -m http.server 8787 --directory web/console`.

## Live sequence (about three minutes, zero funds)

1. `gammadesk --version` and `gammadesk doctor` show the pin (11.3.16) and a healthy environment.
2. `gammadesk discover` scans the chain registry and fetches manifests; mention the 35 to 60 second first run and that results are cached and dated.
3. `gammadesk show desearch` shows identity, endpoints, payments and the publisher cross-check.
4. `gammadesk balance desearch` then `gammadesk balance chutes`: signed btauth/1 requests, HTTP 200 with `signed_hotkey_echo`.
5. `gammadesk gamma balance --netuid 22` and `gamma quote --netuid 22 --amount-tao 0.01`: real chain state and a live quote.
6. `gammadesk gamma mint --netuid 22 --amount-tao 0.01 --daily-cap-gamma 0.5 --dry-run`: plan with fee, effects, policy, marked NOT EXECUTED.
7. `gammadesk gamma spend --netuid 22 --amount-gamma 0.5 --service desearch --dry-run`: correct violation when no deposit exists.
8. Without `--dry-run`, `gamma mint` exits 4 with the gate message. Show it as the safety boundary.
9. `gammadesk ledger` and `ledger --reconcile`: receipts, verification labels, reconciliation note.
10. Browser console: Services, filter desearch, detail page, Gamma overview, ledger, quickstart. Point at the cached label and the read-only notice.

## What not to claim

No paid call, no gamma mint or spend, no per-request chain accounting. If a live endpoint is down, say so and use the dated offline cache, labelled as cached.
