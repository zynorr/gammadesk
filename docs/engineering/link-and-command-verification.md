# Link and command verification

Run on 2026-12-22 against the working tree. Two mechanical checks, both reproducible.

## Markdown links and images

A script parsed every Markdown file in the public set (README.md, CONTRIBUTING.md, SECURITY.md,
CHANGELOG.md and all files under docs/, 21 files in total) and resolved every relative link and
image against the filesystem:

- Relative links and images: 0 broken.
- Stale path references found and fixed before the check passed: quickstart.md,
  docs/engineering-decisions.md, docs/verification-summary.md, docs/screenshots/.
- Em or en dashes remaining in scanned files: 0.

The four screenshots live under docs/assets/ (services-explorer.png, service-details.png,
gamma-overview.png, usage-ledger.png). They are the Chromium 1440 px captures from the Phase 3.6
browser QA run. The README no longer embeds them; the files remain for the docs and the
submission archive.

## CLI help capture

Every command and option in docs/cli-reference.md was compared with `--help` output from the
installed CLI in the production venv (`gammadesk 0.1.0 (bittensor pin 11.3.16)`):

| Command | Options captured | Docs match |
|---|---|---|
| root | `--version`, `--help`, 11 commands | yes |
| doctor | `--offline` | yes |
| network | none | yes |
| discover | `--refresh --offline --no-names --json` | yes |
| services | `--json` | yes |
| show `<target>` | `--json` | yes |
| balance `<service>` | `--json` | yes |
| models `<service>` | `--limit --json` | yes |
| ledger | `--service --limit --export --out --reconcile --json` | yes |
| wallet list | `--json` | yes |
| wallet select `<wallet>` | `--hotkey/-H` (required) | yes |
| gamma balance | `--netuid --json` | yes |
| gamma deposits | `--json` | yes |
| gamma spent | `--netuid` (required), `--service-hotkey --json` | yes |
| gamma quote | `--netuid --amount-tao` (both required), `--json` | yes |
| gamma mint | `--netuid --amount-tao --daily-cap-gamma --max-spend-tao --dry-run --json` | yes |
| gamma spend | `--netuid --amount-gamma --service --service-hotkey --max-spend-tao --dry-run --json` | yes |
| console export | `--out` (default web/console) | yes |

## Offline commands exercised in this pass

`gammadesk --version` printed `gammadesk 0.1.0 (bittensor pin 11.3.16)`. Help output was captured
for all 18 command paths above. Network-touching examples in the docs (discover, balance, gamma
quote) were left to the recorded 2026-12-22 evidence rather than re-run during the writing pass;
that evidence is listed in docs/engineering/verification-summary.md. Nothing in the docs claims a
command was executed here that was not.
