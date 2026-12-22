# Testing

Four suites, one marker per suite, plus a financial marker that is never active by default.

| Marker | What it covers | Network | Default |
|---|---|---|---|
| `unit` | pure logic: validation, formatting, ledger helpers, gamma helpers | no | yes |
| `integration` | normaliser, fetcher, scanner, CLI wiring with fixtures | no | yes |
| `security` | SSRF, URL safety, signer negative cases, pinned transport, XSS fixtures | no | yes |
| `live` | mainnet reads, manifest fetches, signed balance calls | yes | no (`RUN_LIVE=1`) |
| `financial_authorization_required` | anything that would broadcast or pay | yes | never |

Commands:

```bash
pytest                                    # offline suite (addopts: not live, not funded)
RUN_LIVE=1 pytest -m live -v              # read-only live suite
pytest --cov=gammadesk                    # coverage

An explicit `-m` on the command line replaces the `addopts` marker expression, so use
`-m "not live and not financial_authorization_required"` if you pass one by hand; `-m "not live"`
alone would select the funded-gate placeholder, which fails without wallet-owner authorization.
```

## What the offline suite asserts

- Validation: SS58 checksum, NetUID ranges, Decimal parsing and formatting, URL safety including IPv4-mapped IPv6, NAT64 well-known and local-use prefixes, link-local and metadata addresses.
- Fetcher: HTTPS-only, redirect re-validation, size cap, HTML and malformed JSON classification, DNS transient retry limited to `dns_fail`.
- Normaliser: tolerant classification of the real manifest shapes seen on chain, publisher cross-check semantics, a fixture per classification.
- Scanner: stale-snapshot fallback labelled `manifest_stale_cache`, no silent fresh labelling.
- Signer: golden btauth/1 vector, tampered body, tampered path, wrong method, wrong receiver, replay, clock skew (15 negative checks).
- Pinned transport: resolution happens once, private answers are rejected, SNI and Host keep the hostname, redirects are re-pinned.
- Adapters: URL re-validation raises a security error before headers are attached.
- Ledger: idempotent insert, verification labels, reconciliation with Decimals, exports.
- CLI: help, exit codes, JSON mode, error remediation, Rich escaping of hostile manifest strings.

## What the live suite asserts

Mainnet reads (subnets, services registry, gamma storage), manifest fetch through the hardened fetcher, six signed balance calls (Desearch, Chutes, SayGM, Engy, Hippius, Targon), model catalogs and pricing for Chutes and SayGM. It never mints, spends or calls a paid endpoint.

## Mutation checks

When you change a security check, confirm its tests fail with the protection removed:
drop the receiver check in the signer, ignore the gate in the executor, skip private-IP
rejection or remove the ledger uniqueness constraint. Each of those mutations should make
the relevant test fail.

## Adding a regression test

Every bug fix gets a test that fails without the fix. Fixtures for manifests live in `tests/fixtures/manifests/` and are sanitised copies of real responses. Never commit real wallet material, tokens or live signed headers.
