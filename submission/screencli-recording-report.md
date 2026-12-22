# ScreenCLI Recording & Verification Report

Date: 2026-12-22 (UTC) · Tool: **screencli 0.3.0** (npm `screencli`, run via `npx --yes screencli`)
Runtime prepared for this environment: Node.js v26.15.1 (linux-x64, installed to `/home/lawes/node`
because WSL had only the Windows npm shim).

## What was attempted and verified

| Step | Command | Observed result |
|---|---|---|
| Version | `npx screencli --version` | `0.3.0` |
| Help | `npx screencli --help` | Commands: `init, record, export, login, logout, whoami, recordings, delete, upload, render, help` |
| record help | `npx screencli record --help` | Flags incl. `-p`, `-o`, `--viewport`, `--local`, `--ci`, `--json`, `--max-steps`, `--background`, `--no-headless`, `--auth`, `--login` |
| export help | `npx screencli export --help` | Presets: youtube (default), twitter, instagram, tiktok, linkedin, github-gif |
| Auth state | `npx screencli whoami` | **"Not logged in. Run: npx screencli login"** |
| Fail-fast record | `npx screencli record http://127.0.0.1:8799/app/ -p "…" --local --ci --json` | `{"verdict":"inconclusive","reason":"No SCREENCLI_TOKEN or ANTHROPIC_API_KEY set. CI runs need one of these."}` |

## Verdict on this environment: **BLOCKED on credentials (no fake pass)**

- The installed CLI's AI-driven `record` requires either an interactive GitHub login
  (`npx screencli login`) or an API token (`SCREENCLI_TOKEN` / `ANTHROPIC_API_KEY`). Neither was
  available; no login was performed; no API key was invented. (The website's "no account needed
  for first run" describes a newer flow than npm `0.3.0`, which fails fast with the message above.)
- The documented `verify` subcommand does **not** exist in 0.3.0 (assertion-based verification in
  this version is expressed through the `record -p` prompt).
- No recording was uploaded or shared; no cloud browser touched the local URL
  (`http://127.0.0.1:8799/app/`, served inside WSL).

## Fallback executed instead (documented, genuine footage)

- Browser walkthrough recorded locally with **Playwright/Chromium** (same engine family),
  1920×1080, real console, real exported data → composed into the demo video with a labelled
  caption bar ("Web console walkthrough — real Chromium (Playwright) …").
- Terminal segments recorded via `script` pseudo-terminal capture and rendered to 1080p frames
  (captions per step; long tables abbreviated on-screen with a pointer to the full capture).
- Assembled movie: `submission/assets/gammadesk-demo.mp4` (~2:30, H.264 1920×1080 30 fps, silent,
  on-screen captions; narration script in demo-script.md).

## Ready-to-run ScreenCLI commands (once owner supplies `SCREENCLI_TOKEN` or completes `npx screencli login`)

Best run with Linux Node (`PATH=/home/lawes/node/bin:$PATH`) and the console server on
`http://127.0.0.1:8799/app/` (local browser ⇒ localhost is reachable; a cloud-recording variant
would require a sanitized preview URL — none was created or uploaded).

1. Console journey (record + assertion):
```bash
npx screencli record http://127.0.0.1:8799/app/ \
  -p "Open the GammaDesk Services Explorer; confirm the cached snapshot banner and at least 30 service rows; filter for desearch; open its detail page; confirm NetUID 22 and an Endpoints section; open the Usage Ledger and confirm request rows render; finish on Quickstart; report pass only if every step holds and no browser errors appear." \
  --local --background slate -o /home/lawes/p4_scl_recordings
```
2. Gamma overview assertion:
```bash
npx screencli record http://127.0.0.1:8799/app/ \
  -p "Open the Gamma overview tab and confirm the read-only indicators and oracle information are visible, with no executed-transaction content implied; finish on the tab and report pass only if it holds." \
  --local
```
3. Ledger assertion:
```bash
npx screencli record http://127.0.0.1:8799/app/ \
  -p "Open the Usage Ledger tab, confirm request rows with verification labels are visible and the local-receipts framing note is present; report pass only if it holds." \
  --local
```
4. Export once a recording directory exists:
```bash
npx screencli export ./recordings/<dir> --preset youtube -o demo-screencli.mp4
```

All prompts use observable browser outcomes per `https://screencli.sh/docs/writing-prompts`;
none assert private backend state.
