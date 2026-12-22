"""Normalizer tests against the 32 real manifest fixtures from the Phase 2 audit."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from gammadesk.registry.fetcher import FetchResult
from gammadesk.registry.models import ServiceEntry
from gammadesk.registry.normalizer import normalize_service

FIXTURES = Path(__file__).parent.parent / "fixtures"


def _load_case(netuid: int):
    services = json.loads((FIXTURES / "services_v2.json").read_text(encoding="utf-8"))
    report = json.loads((FIXTURES / "manifests_report.json").read_text(encoding="utf-8"))
    rec = next(r for r in report if r["netuid"] == netuid)
    entries = services["services"][str(netuid)]["entries"]
    hk, meta = next(iter(entries.items()))
    entry = ServiceEntry(
        netuid=netuid,
        subnet_name=services["services"][str(netuid)].get("name"),
        service_hotkey=hk,
        manifest_url=meta["url"],
        owner_flag=meta.get("owner"),
    )
    raw_path = FIXTURES / "manifests" / f"{netuid}.raw"
    body = raw_path.read_bytes() if raw_path.exists() else None
    fetch = FetchResult(
        url=meta["url"],
        status=rec.get("status"),
        body=body,
        error=rec.get("error"),
    )
    return entry, fetch


def _all_netuids():
    services = json.loads((FIXTURES / "services_v2.json").read_text(encoding="utf-8"))
    return sorted(int(k) for k in services["services"])


@pytest.mark.integration
def test_all_32_entries_classified():
    results = []
    for nid in _all_netuids():
        entry, fetch = _load_case(nid)
        results.append(normalize_service(entry, fetch))
    counts = {}
    for r in results:
        counts[r.verification] = counts.get(r.verification, 0) + 1
    assert len(results) == 32
    assert counts.get("manifest_ok") == 27
    assert counts.get("manifest_partial") == 1
    assert counts.get("html_not_manifest") == 3
    assert counts.get("unreachable") == 1
    json_ok = [r for r in results if r.verification in ("manifest_ok", "manifest_partial")]
    assert len(json_ok) == 28
    assert sum(1 for r in json_ok if r.publisher_onchain_match) == 28
    assert sum(1 for r in json_ok if r.btauth) == 25
    assert sum(1 for r in json_ok if r.balance_url) == 27


@pytest.mark.integration
def test_chutes_normalized_fields():
    entry, fetch = _load_case(64)
    r = normalize_service(entry, fetch)
    assert r.verification == "manifest_ok"
    assert r.service_name == "Chutes"
    assert r.gamma is True and r.btauth is True
    assert r.publisher_onchain_match is True
    assert r.balance_url
    assert len(r.endpoints) >= 2
    assert r.category == "inference"


@pytest.mark.integration
def test_partial_and_html_cases():
    entry, fetch = _load_case(25)  # UR: gamma but no balance/btauth fields
    r25 = normalize_service(entry, fetch)
    assert r25.verification == "manifest_partial"
    entry, fetch = _load_case(36)  # Weir: returns HTML
    r36 = normalize_service(entry, fetch)
    assert r36.verification == "html_not_manifest"
    entry, fetch = _load_case(110)  # Green Compute: unreachable at audit time
    r110 = normalize_service(entry, fetch)
    assert r110.verification == "unreachable"


def test_malformed_inputs_never_raise():
    entry = ServiceEntry(netuid=999, service_hotkey="x", manifest_url="https://example.com/m.json")
    for body, expected in [
        (b"{not json", "unparseable_not_json"),
        (b"[1,2,3]", "json_not_object"),
        (b"<!doctype html><html></html>", "html_not_manifest"),
    ]:
        r = normalize_service(entry, FetchResult(url="u", status=200, body=body))
        assert r.verification == expected
    r = normalize_service(entry, FetchResult(url="u", status=None, error="dns_fail"))
    assert r.verification == "unreachable"
    r = normalize_service(entry, FetchResult(url="u", status=500, body=b"err"))
    assert r.verification == "unreachable"
