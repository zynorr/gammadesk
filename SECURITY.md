# Security Policy

## Supported versions

`0.1.x` receives security fixes.

## Reporting a vulnerability

Open a private security advisory on this repository (Security tab, "Report a vulnerability"). Do not open a public issue. Include reproduction steps, affected files and impact. This is a volunteer project; expect a reply within a few days.

## Scope

In scope: SDK usage and btauth/1 canonicalisation bugs, SSRF or redirect handling in `registry/fetcher.py` and the service adapters, the pinned transport in `net.py`, ledger data handling, console escaping, authorization gate bypasses, secret leakage through logs or CLI output.

Out of scope: incidents inside Bittensor mainnet or the subnet services themselves, denial of service against your own machine, dependency advisories already reported upstream (`pip-audit` is run against this tree).

The security model, the protections in place and the residual risks (including the DNS resolver trust assumption after IP pinning) are documented in [docs/security.md](docs/security.md). The financial execution gate is described in [docs/gamma-payments.md](docs/gamma-payments.md): broadcasting requires `~/.gammadesk/authorization.json` with an exact scope match and the CLI never creates that file. Never include seed phrases or keyfiles in a report; redact them.
