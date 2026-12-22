# Services and manifests

## The on-chain registry

Subnets publish paid services in the chain's `services` storage. The scanner enumerates every subnet (`subnets.all()`) and reads `services` for each NetUID. An entry is a service hotkey mapped to a manifest URL (and an owner flag). At the 2026-12-22 scans there were 32 such entries across 143 subnets; treat the count as an observation, not a property of the protocol.

If a NetUID publishes more than one entry, GammaDesk uses the first and notes it in debug logs. The snapshot records the block and scan time; `discover` refreshes it when older than one hour.

## Manifest shape (version 1)

The format is informal. Fields seen in the wild:

| Field | Notes |
|---|---|
| `version`, `name`, `description` | Free-form identity fields |
| `publishers` | Array of `{netuid, hotkey}`; GammaDesk compares hotkeys for equality with the on-chain service hotkey |
| `services` | Array of endpoint descriptors: `type` (openapi, http, mcp, docs), `name`, `endpoint`, plus often `spec`/`openapi`, `models`, `pricing` |
| `payments` | Array of payment descriptors: `type` (`gamma`, `x402`), `signature` (`btauth/1`), `balance` URL, `terms` |
| `pricing`, `docs`, `keys` | Optional top-level links |

A publisher match is a text equality check. It is not a cryptographic signature over the manifest contents, and the docs and console say so.

## Normalisation and classification

Normalisation never raises on hostile input. Each manifest becomes a record with one verification class:

| Class | Meaning |
|---|---|
| `manifest_ok` | JSON manifest declaring gamma payment and a balance URL; publisher matched |
| `manifest_partial` | JSON manifest missing one of those pieces (for example no balance URL) |
| `manifest_stale_cache` | Live fetch failed; the last cached 200 body for the same URL was served, labelled |
| `html_not_manifest` | The URL returned a web page |
| `unparseable_not_json`, `json_parse_error`, `json_not_object` | Body is not a JSON object |
| `rejected_oversize` | Body exceeded the 1 MB cap |
| `unreachable` | Fetch error or non-200 response |

Real-world quirks the normaliser tolerates: list-typed fields (SN117 `pricing` is a list), missing payment fields (SN25), alternate balance paths (SN58), nonstandard top-level keys on pilot services (SN134), and manifest URLs that point at home pages (SN36, SN80, SN103 at capture time).

What each scan saw on 2026-12-22 (block 9,775,155): 32 entries, 31 of 32 manifests fetched, 27 `manifest_ok`, 1 partial, 3 HTML, 1 unreachable, and 28 of 28 JSON manifests matching their on-chain publisher hotkey.

## Adapters

Discovery covers every registry entry; 24 services have a verified balance adapter. Six have service-specific classes with extra capabilities (table below). 18 more share the standard gamma balance schema and use the manifest-driven `ManifestBalanceAdapter` (`services/generic.py`), which reads `balance_url` from the manifest and takes the path convention from `services/registry.py::GENERIC_BALANCE_NETUIDS`. All adapters subclass `BaseServiceAdapter`, which provides signing, HTTP with URL safety, ledger recording and the hotkey echo check.

| Service | NetUID | Balance endpoint | Signing detail | Other verified capability |
|---|---:|---|---|---|
| Desearch | 22 | `/desearch/balance` | Bare path | Pricing document (`pricing.json`) |
| Chutes | 64 | `/gamma/balance` | Bare path | Signed model catalogue (`/gamma/models`, USD and TAO prices) |
| SayGM | 28 | `/balance` | `?hotkey=<ss58>` inside the signed path | Public model list (`/v1/models`) |
| Engy | 53 | `/gamma/balance` | `?hotkey=<ss58>` inside the signed path | Public model list (`/v1/models`) |
| Hippius | 75 | `/api/billing/gamma/balance` | `?hotkey=<ss58>` inside the signed path | None beyond balance |
| Targon | 4 | `/tha/v3/me/balance` | `?hotkey=<ss58>` inside the signed path | None beyond balance |

Balance responses share one schema: `{hotkey, credited_usd, used_usd, remaining_usd}` as decimal strings (some providers add fields such as `balance_usd` or `currency`; SN67 returns only `remaining_usd`). GammaDesk verifies the echoed `hotkey` equals the signing identity and labels the receipt `signed_hotkey_echo` when it does.

### Manifest-verified balance services

18 further services were verified live on 2026-12-22 with a signed btauth/1 GET (HTTP 200 and the signing hotkey echoed). They need no service-specific class.

| NetUID | Service | Signed path |
|---:|---|---|
| 19 | blockmachine | `?hotkey=<ss58>` |
| 23 | Trishool | `?hotkey=<ss58>` |
| 24 | ms.computer sandboxes | `?hotkey=<ss58>` |
| 26 | Pocket | `?hotkey=<ss58>` |
| 34 | Yugos | bare path |
| 51 | Lium | `?hotkey=<ss58>` |
| 67 | Harnyx Research | bare path |
| 76 | Ormas | `?hotkey=<ss58>` |
| 81 | Reliquary | `?hotkey=<ss58>` |
| 85 | VIDAIO | `?hotkey=<ss58>` |
| 90 | KubeTEE | `?hotkey=<ss58>` |
| 91 | Ephemeris | `?hotkey=<ss58>` |
| 94 | Cathedral | `?hotkey=<ss58>` |
| 105 | Beam | `?hotkey=<ss58>` |
| 116 | Carbon | `?hotkey=<ss58>` |
| 118 | Ditto | `?hotkey=<ss58>` |
| 127 | Zils | `?hotkey=<ss58>` |
| 130 | Atlasbox | `?hotkey=<ss58>` |

`gammadesk balances` runs all 24 in one table. SN117 EveryFrame answered HTTP 402 to an unfunded hotkey and is not counted as verified; services without a verified balance adapter stay unadapted and `balance` reports them as unsupported.

Paid operations (`desearch.web_search`, `chutes.chat_completions`) are implemented behind the wallet-owner authorization gate. `gammadesk call ... --dry-run` prints the request and the exact authorization scope; without the matching `~/.gammadesk/authorization.json` the adapter refuses with exit code 4 before signing ("No paid request was sent."). The gate lives in the adapter, so a direct Python call is refused the same way. No paid call has been executed; the path is covered by offline tests only.

## Coverage tiers

Do not merge these numbers:

1. Discovered services: every registry entry found in the current scan.
2. Manifests retrieved: an HTTP 200 body was fetched.
3. Manifests normalised: a usable record with a verification class.
4. Authentication verified: a signed balance request returned 200 with the hotkey echoed.
5. Paid service tested: an actual paid API call succeeded. Zero at the time of writing; the funded gate is closed.

## Inspecting a service

```bash
gammadesk services
gammadesk show 22
gammadesk show desearch --json
```

`show` prints the manifest URL, on-chain service hotkey, publisher match, endpoints, payments block and quick commands. The JSON form carries the full normalised record, including every raw endpoint and payment descriptor.
