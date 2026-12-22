# Submission Checklist — GammaDesk (Track 2)

Prepared 2026-12-22 (UTC). Rules re-verified against the live HackQuest page this date.

## Competition facts (live-verified 2026-12-22)

- Track: **Track 2 — Developer Tools & Infrastructure** (prizes: $1,500 / $1,000 + 5×$100 community).
- **Final deadline: Jan 19, 2027 15:59 UTC+8 = Jan 19 07:59 UTC = Jan 19 10:59 EAT (UTC+3).**
- Reward announcement: Jan 23, 2027 15:59 UTC+8 = 10:59 EAT.
- **Schedule change noticed this check:** Checkpoint #2 (Working Prototype) window now runs
  Dec 13 16:00 – **Dec 25, 2026 15:59 UTC+8 (= Dec 25 10:59 EAT)** — previously reported as
  closing Dec 22. If CP2 was not yet submitted, submit it via the official Typeform
  (link in the hackathon page schedule) before Dec 25 10:59 EAT. CP1 closed Dec 9.
- Submission requirements (verbatim structure): Project Overview & Track Selection · GitHub
  Repository & Working Prototype (open-source, setup instructions, technical docs, functional
  PoC) · Demo Video (video or live walkthrough) · Testnet NetUID (Track 1 only — N/A here) ·
  Short Pitch (deck or written GTM summary).
- Pre-existing projects: allowed only with clear disclosure; judges evaluate new hackathon-window
  work. **Our disclosure** is in README `## Hackathon disclosure` (built entirely during the
  hackathon; first commit cd190db 2026-12-22; no pre-existing code).
- Team 1–5, one project per participant; eligibility 18+; prizes via USDC within 30 days + KYC.

## Mandatory deliverables — status

| Requirement | Artifact | Status |
|---|---|---|
| Project name/description/track | `submission/project-overview.md` (ready-to-paste text) | ✅ complete |
| Open-source repo + prototype | Local git repo, 168+ files, MIT, README w/ quickstart+screens+disclosure, tests (92 offline + 13 live), uv.lock, clean-room wheel verified | ✅ complete locally — **push requires approval** |
| Demo video | `submission/assets/gammadesk-demo.mp4` (2:31, 1920×1080 h264, **narrated AAC voice track + captions**; silent master `gammadesk-demo-silent.mp4`) + `demo-script.md` + `video-quality-report.md` + captures in `demo-captures/` | ✅ complete & ffprobe/frame-verified |
| Short pitch / GTM | `submission/project-pitch.md` (10s/30s/90s + 5 slides + GTM) | ✅ complete |
| Evidence & Q&A (support) | `final-evidence-register.md`, `final-judging-assessment.md`, `judge-questions.md` | ✅ complete |
| ScreenCLI report | `screencli-recording-report.md` (blocked on credentials in this env — commands ready-to-run; Playwright fallback executed) | ✅ documented honestly |
| Testnet NetUID | Not applicable (Track 1 only) | N/A |

## Submission-form paste map (when submitting on HackQuest)

| Field | Use |
|---|---|
| Project name | GammaDesk |
| Track | Track 2 — Developer Tools & Infrastructure |
| Concise description | `project-overview.md` opening + precision line (or 30-second pitch) |
| GitHub URL | After owner pushes the repo (checklist item A1) |
| Demo video | Upload `submission/assets/gammadesk-demo.mp4` (or link once hosted) |
| Pitch | `project-pitch.md` text; slide deck section included |
| Pre-existing disclosure | README Hackathon disclosure paragraph |

## Pre-submission sanity (rerun at T-0)

```bash
cd /mnt/c/Users/HP/Documents/Bittensor/gammadesk
git status --short && git log --oneline -3
/home/lawes/gd_prod_venv/bin/python -m pytest -q            # expect 92 passed, 1 skipped, 1 deselected
/home/lawes/gd_prod_venv/bin/ruff check --no-cache src tests # All checks passed!
/home/lawes/ffprobe -v error -show_entries format=duration -of default=nw=1 submission/assets/gammadesk-demo.mp4  # 151.2s
```

## External actions requiring explicit owner approval (NOT performed)

1. **A1 — GitHub push / public repo** (create remote, push `master` incl. `submission/`; verify the
   README screenshot paths render on GitHub).
2. **A2 — HackQuest submission** (Register/Submit with the paste map above).
3. **A3 — (Optional) CP2 Typeform** if not already submitted before Dec 25 10:59 EAT.
4. **A4 — (Optional) Funded micro-payment gate** (wallet-owner authorization file; ≈ 0.0107 TAO
   ≈ $1.78; runbook docs/gamma-payments.md) → enables the paid-call proof and a v2 demo segment.
5. **A5 — (Optional) ScreenCLI re-record** once `SCREENCLI_TOKEN`/`ANTHROPIC_API_KEY` or
   `npx screencli login` is available; commands ready in screencli-recording-report.md.
6. **A6 — (Optional) PyPI release** (`uv build` artifacts verified; not published).

## Known gaps & disclosures to keep visible

- Paid consumption/gamma execution NOT executed (gate closed; labelled everywhere incl. video).
- 32 services discovered / 6 auth+balance tested / 0 paid-tested — tiers never merged.
- ScreenCLI AI recording blocked on credentials here; browser footage recorded with local
  Playwright/Chromium (labelled in the video).
- Video is 2:31 with synthesized narration + captions (silent master kept as `gammadesk-demo-silent.mp4`).
- Demo shows ledger with 11+ receipts; console export timestamp visible in footage (real).

## Exact submission checklist (tick in order)

- [ ] 1. Decide A1 (push repo) → get public GitHub URL.
- [ ] 2. Open README on GitHub; confirm 4 screenshots render; confirm disclosure section visible.
- [ ] 3. Upload `submission/assets/gammadesk-demo.mp4` to the submission form (or a shareable host).
- [ ] 4. Paste overview + pitch + disclosure; select Track 2.
- [ ] 5. (If needed) submit CP2 by Dec 25 10:59 EAT.
- [ ] 6. Submit the project on HackQuest **before Jan 19 10:59 EAT (07:59 UTC)**.
- [ ] 7. Archive confirmation screenshots; note reward date Jan 23 10:59 EAT.
- [ ] 8. Optional post-submission: A4 funded gate → paid-proof v2 clip; A5 ScreenCLI re-record.
