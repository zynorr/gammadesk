# Video Quality Report — submission/assets/gammadesk-demo.mp4

Verified 2026-12-22 with ffprobe + frame inspection (ffmpeg static build).

## Technical facts (measured)

| Property | Value |
|---|---|
| Container / codec | MP4 / H.264 (libx264, CRF 20, yuv420p, +faststart) |
| Resolution / fps | 1920×1080 / 30 |
| Duration | **151.23 s (2:31)** |
| File size | 3,876,230 bytes silent master (`gammadesk-demo-silent.mp4`); **6,464,251 bytes voiced (`gammadesk-demo.mp4`)** |
| Audio | **AAC narration, 48 kHz stereo, 192 kbps** — synthesized voice (`en-US-GuyNeural` via `edge-tts`) + on-screen captions; silent master retained |
| Captions | burned into cards + per-scene caption bars (terminal segments & browser segment) |

## Segment map (assembled, verified via concat list)

| # | Segment | Duration | Source |
|---|---|---:|---|
| 1 | Intro card | 9 s | PIL render (`card_intro.png`) |
| 2 | Try-it-in-60-seconds card | 8 s | PIL render (`card_howto.png`) |
| 3 | Terminal session 1 | ~62 s | REAL capture `demo-captures/terminal-session.txt` (live discover, show, signed balances, gamma reads/quote, mint dry-run, gate refusal exit 4, ledger, reconcile) rendered to frames |
| 4 | Mid card (web console) | 5 s | PIL render |
| 5 | Browser walkthrough | 27.6 s | REAL Chromium (Playwright) recording of `http://127.0.0.1:8799/app/` — filter desearch → detail → gamma → ledger → quickstart; caption bar overlaid via PIL+ffmpeg overlay |
| 6 | Mid card (more CLI) | 5 s | PIL render |
| 7 | Terminal session 2 | ~19 s | REAL capture `demo-captures/terminal-session-2.txt` (models chutes prices, spend dry-run violation, console export) |
| 8 | Evidence card (LIVE vs BLOCKED) | 16 s | PIL render (`card_outro.png`) |

## Voice track (added 2026-12-22, after the initial release)

- Voice: `en-US-GuyNeural` (neural TTS via `edge-tts`), rate +4% — every clip fit its scene at the
  baseline rate; no tempo stretching needed.
- Structure: 8 per-scene clips synthesized from the narration lines in `demo-script.md`, placed at
  the exact segment offsets (0.0, 9.0, 17.0, 79.03, 84.03, 111.6, 116.6, 135.23 s) with ffmpeg
  `adelay` + `amix` (normalize=0), padded to the full 151.23 s, encoded AAC 48 kHz stereo 192 kbps.
- Measured: mean volume −24.9 dB, max −4.6 dB (no clipping); full decode with zero errors;
  silence-map speech blocks align to their scenes; the video stream was copied, not re-encoded.
- Silent master retained: `submission/assets/gammadesk-demo-silent.mp4`.
- Generation artifacts: clips `/home/lawes/vo_clips/`, manifest `/home/lawes/vo_manifest.json`,
  script `/home/lawes/p6_add_voice.py`, final mux `/home/lawes/p6_mux_final.sh`.

## Verification performed

- `ffprobe`: h264 / 1920×1080 / yuv420p / 30 fps / 151.233 s / size above.
- Frames extracted from the FINAL file at 0:05, 1:35, 2:23 and inspected visually:
  - 0:05 intro card (title, tagline, zero-funds + gate-closed notice) — correct.
  - 1:35 console Service detail for Desearch SN22 (`manifest_ok`, service hotkey, publisher match yes,
    gamma/btauth, balance URL, endpoints, payments, quick commands) with the "cached snapshot · NOT live"
    banner and the Playwright caption bar — correct.
  - 2:23 "What this demo proved" card (LIVE lines + "BLOCKED & labelled … ~$1.78 runbook") — correct.
- No terminal output was edited; terminal segments are renders of real control-character-stripped
  `script(1)` captures. Long tables (discover) are abbreviated ON SCREEN with the note
  "lines abbreviated for video — full output: submission/demo-captures/terminal-session.txt".
  Idle spinner frames were removed (standard idle trimming; final state + notes shown).
- Browser footage is the untouched real console; the only overlay is the labelled caption bar; a
  cursor dot/click ring was injected for visibility (cosmetic).

## Honesty checklist (must hold for any re-record)

- No paid transaction, gamma mint/spend, service credit or paid API response appears anywhere.
- Gate refusal (exit 4) is shown as a feature, with its error text unmodified.
- Cached data is always shown with its NOT-live labelling where present in the UI.
- "BLOCKED" is stated on the evidence card; tiers are never merged.

## Known limitations

- Length is 2:31 vs the proposed 3–4 min target: every planned scene is present; per-frame pacing
  is 3.1 s and cards 5–16 s. Extending is safe (slow frame durations or add the Scene-1 narration
  pauses) without changing content.
- Voice is synthesized (edge-tts en-US-GuyNeural); a human-recorded voice-over can replace it using the same narration lines and scene timings in demo-script.md.md contains timed narration lines
  to record over the video if desired.
- Browser portion recorded via local Playwright/Chromium (not ScreenCLI AI recording — blocked on
  credentials; see screencli-recording-report.md, which includes ready-to-run ScreenCLI commands).
- Terminal typography: DejaVu Sans Mono 19 px; long lines hard-wrapped at 116 chars (content intact).

## Reproduce

All scripts: `/home/lawes/p4_terminal_run.sh`, `p4_terminal2_run.sh`, `p4_pw_record.py`,
`p4_render_terminal.py`, `p4_render_misc.py`, `p4_card_howto.py`, `p4_compose3.sh`+`p4_compose4.sh`
(frames under `/home/lawes/p4_frames`, segments `p4_seg_*.mp4`).
