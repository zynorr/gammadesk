"""Manifest normalization with explicit verification classes.

Never raises on hostile input: every failure becomes a classified
NormalizedService record with a reason.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime

from gammadesk.registry.fetcher import FetchResult
from gammadesk.registry.models import (
    VERIFICATION_HTML,
    VERIFICATION_NOT_JSON,
    VERIFICATION_NOT_OBJECT,
    VERIFICATION_OK,
    VERIFICATION_OVERSIZE,
    VERIFICATION_PARTIAL,
    VERIFICATION_UNREACHABLE,
    Endpoint,
    NormalizedService,
    Payment,
    ServiceEntry,
)
from gammadesk.registry.security import MAX_MANIFEST_BYTES, url_safety_issues

_CATEGORY_KEYWORDS = {
    "search": ("search", "web", "crawl", "index"),
    "inference": ("inference", "llm", "chat", "language model", "completion", "model"),
    "storage": ("storage", "s3", "object", "bucket"),
    "compute": ("gpu", "compute", "container", "vm", "machine", "cloud"),
    "rpc": ("rpc", "node", "blockchain"),
    "data": ("data", "dataset", "dataset", "telemetry"),
    "robotics": ("robot",),
    "media": ("video", "image", "audio", "voice", "creative"),
}


def utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _str_or_none(value, maxlen: int = 400) -> str | None:
    """Tolerant string coercion for untrusted manifest fields.

    Manifests in the wild use strings, lists (e.g. SN117 pricing is a list of
    URLs) and nulls interchangeably. Never raise; join lists, drop anything else.
    """
    if isinstance(value, str):
        return value[:maxlen]
    if isinstance(value, (list, tuple)):
        joined = ", ".join(str(x) for x in value if isinstance(x, (str, int, float)))
        return joined[:maxlen] if joined else None
    return None


def guess_category(name: str | None, description: str | None) -> str:
    text = f"{name or ''} {description or ''}".lower()
    for cat, words in _CATEGORY_KEYWORDS.items():
        if any(w in text for w in words):
            return cat
    return "other"


def normalize_service(entry: ServiceEntry, fetch: FetchResult) -> NormalizedService:
    """Merge an on-chain registry entry with its fetched manifest."""
    base = dict(
        netuid=entry.netuid,
        subnet_name=entry.subnet_name,
        service_hotkey=entry.service_hotkey,
        manifest_url=entry.manifest_url,
        manifest_final_url=fetch.final_url,
        owner_flag=entry.owner_flag,
        last_checked=utc_now_iso(),
        url_safety_issues=url_safety_issues(entry.manifest_url),
    )

    if fetch.error or fetch.status != 200 or fetch.body is None:
        err = fetch.error or f"http_{fetch.status}"
        return NormalizedService(
            **base, verification=VERIFICATION_UNREACHABLE, error=err[:200]
        )

    body = fetch.body
    if len(body) > MAX_MANIFEST_BYTES:
        return NormalizedService(**base, verification=VERIFICATION_OVERSIZE, error="oversize")

    stripped = body.lstrip()
    if stripped.startswith(b"<"):
        return NormalizedService(
            **base, verification=VERIFICATION_HTML, error="manifest_url_returned_html"
        )

    try:
        data = json.loads(body.decode("utf-8"))
    except Exception:
        return NormalizedService(
            **base, verification=VERIFICATION_NOT_JSON, error="body_is_not_json"
        )

    if not isinstance(data, dict):
        return NormalizedService(
            **base, verification=VERIFICATION_NOT_OBJECT, error="json_not_an_object"
        )

    raw_services = data.get("services") if isinstance(data.get("services"), list) else []
    raw_payments = data.get("payments") if isinstance(data.get("payments"), list) else []

    endpoints: list[Endpoint] = []
    for s in raw_services:
        if isinstance(s, dict):
            endpoints.append(
                Endpoint(
                    type=_str_or_none(s.get("type"), 60),
                    name=_str_or_none(s.get("name"), 120),
                    endpoint=_str_or_none(s.get("endpoint")),
                    spec=_str_or_none(s.get("spec") or s.get("openapi")),
                    models=_str_or_none(s.get("models")),
                    pricing=_str_or_none(s.get("pricing")),
                )
            )

    payments: list[Payment] = []
    for p in raw_payments:
        if isinstance(p, dict):
            payments.append(
                Payment(
                    type=_str_or_none(p.get("type"), 60),
                    signature=_str_or_none(p.get("signature"), 60),
                    balance=_str_or_none(p.get("balance")),
                    terms=_str_or_none(p.get("terms")),
                )
            )

    publishers = data.get("publishers") if isinstance(data.get("publishers"), list) else []
    publisher_match = any(
        isinstance(p, dict) and p.get("hotkey") == entry.service_hotkey for p in publishers
    )

    gamma = any(p.type == "gamma" for p in payments)
    btauth = any(p.signature == "btauth/1" for p in payments)
    balance_url = next((p.balance for p in payments if p.balance), None)

    desc = data.get("description")
    desc = desc[:200] if isinstance(desc, str) else None
    name = data.get("name") if isinstance(data.get("name"), str) else None
    version = data.get("version") if isinstance(data.get("version"), int) else None

    verification = VERIFICATION_OK if (gamma and balance_url) else VERIFICATION_PARTIAL

    return NormalizedService(
        **base,
        service_name=name,
        description=desc,
        category=guess_category(name, desc),
        manifest_version=version,
        endpoints=endpoints,
        payments=payments,
        gamma=gamma,
        btauth=btauth,
        balance_url=balance_url,
        pricing_url=_str_or_none(data.get("pricing")),
        docs_url=_str_or_none(data.get("docs")),
        publisher_onchain_match=publisher_match,
        verification=verification,
        error=None,
    )
