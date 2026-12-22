# GammaDesk — Demo Script (final video + narration)

Deliverable: `submission/assets/gammadesk-demo.mp4` (1920×1080, H.264, 30 fps, ~2 min 30 s, **narrated** — synthesized voice track, `en-US-GuyNeural` via edge-tts, embedded as AAC — plus on-screen caption bars; the narration lines below ARE the embedded voice track; silent master: `submission/assets/gammadesk-demo-silent.mp4`). Captured 2026-12-22 UTC against live mainnet (finney), zero funds, gate closed.
All terminal footage is real captured output (`submission/demo-captures/terminal-session*.txt`);
browser footage is the real console in Chromium (Playwright, local fallback — ScreenCLI AI
recording requires login/API key; see screencli-recording-report.md).

## Scene map (matches the assembled video)

| Time | Scene | On screen | Voice-over (optional narration) |
|---|---|---|---|
| 0:00–0:09 | Intro card | GammaDesk + tagline + zero-funds notice | "Bittensor now publishes paid subnet services on-chain. GammaDesk is the consumer client for them: discover, authenticate, plan, record." |
| 0:09–0:17 | How-to card | 10 commands to try it | "Everything you'll see runs with zero funds in about a minute." |
| 0:17–1:19 | Terminal session 1 | version · doctor · live discover (32 services) · show desearch · signed balance desearch/chutes (200, signed_hotkey_echo) · gamma balance/quote · mint dry-run (NOT EXECUTED) · gate refusal (exit 4) · ledger · reconcile | "One command reads the chain's services registry and classifies every manifest. One command signs a btauth/1 request and the server echoes our hotkey. Quotes and plans come from the chain and the SDK — clearly marked not executed; trying to execute without a wallet-owner file exits 4. Every call lands in a labelled ledger." |
| 1:19–1:24 | Mid card | "Web console — the same registry and ledger, read-only" | "The console is a read-only export of the same data." |
| 1:24–1:52 | Browser walkthrough | Services (32 rows, cached banner) → filter desearch → detail (hotkey/endpoints) → gamma overview → ledger → quickstart | "Same registry, same receipts, safe against hostile manifest strings — 58 of 58 browser checks incl. an XSS dataset." |
| 1:52–1:57 | Mid card | "More from the CLI" | — |
| 1:57–2:16 | Terminal session 2 | models chutes (signed USD prices) · spend dry-run violation (no deposit) · console export | "Signed model pricing, spend planning that refuses without a deposit, and console export." |
| 2:16–2:32 | Evidence card | What this demo proved — LIVE vs BLOCKED | "32 services discovered, six of six signed balances, real quotes and plans, the gate refusing, the ledger reconciled. What we did not do: no gamma was minted or spent — paid calls await the wallet owner's authorization. We labelled it instead of faking it." |

## Claims proven / NOT proven (must stay true in any re-record)

- PROVEN on screen: dynamic registry discovery; manifest classification; publisher cross-check;
btauth/1 signed balance 200s (6 services tested overall; 2 shown); gamma quote; dry-run plans;
gate refusal exit 4; ledger + reconcile; console screens; clean packaging (card facts).
- NOT PROVEN (never implied): gamma mint/spend execution; service-side credit; paid API calls;
per-request chain attribution.

## Recording commands (reproduce)

- Console server: `python3 -m http.server 8799 --bind 127.0.0.1 --directory /home/lawes/pw_site`
  (site built by `/home/lawes/p36_prep_site.py` from repo `web/console` + fresh `gammadesk console export`).
- Terminal capture: `script -qec "bash /home/lawes/p4_terminal_run.sh" submission/demo-captures/terminal-session.txt`
  and `.../p4_terminal2_run.sh` → `terminal-session-2.txt`.
- Browser recording: `/home/lawes/p4_pw_record.py` (Playwright, 1920×1080, cursor dot overlay).
- Assembly: PIL frames (`p4_render_terminal.py`, `p4_render_misc.py`) + `/home/lawes/ffmpeg` concat.
- ScreenCLI-ready commands (once SCREENCLI_TOKEN or ANTHROPIC_API_KEY / login is available):
  see `submission/screencli-recording-report.md`.

## ScreenCLI prompts (ready to run)

```bash
npx screencli record http://127.0.0.1:8799/app/ -p "Open the GammaDesk Services Explorer; confirm the cached snapshot banner and at least 30 service rows; filter for desearch; open its detail page; confirm NetUID 22 and an Endpoints section; open the Usage Ledger and confirm request rows render; finish on Quickstart; report pass only if every step holds and no browser errors appear." --local
```
