"""Stale-cache (last-known-good) fallback tests for manifest refresh."""

from __future__ import annotations

from pathlib import Path

from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.fetcher import FetchResult
from gammadesk.registry.models import RegistrySnapshot, ServiceEntry
from gammadesk.registry.scanner import refresh_manifests

FIX = Path(__file__).parent.parent / "fixtures"
CHUTES_HK = "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV"
URL = "https://api.chutes.ai/gamma/services.json"


class FailingFetcher:
    def fetch(self, url, *, etag=None, last_modified=None, resolver=None):
        return FetchResult(url=url, error="ConnectError: simulated outage")


def _snapshot() -> RegistrySnapshot:
    return RegistrySnapshot(
        scanned_at="2026-12-22T00:00:00Z",
        block=1,
        services={
            "64": ServiceEntry(
                netuid=64, subnet_name="Chutes", service_hotkey=CHUTES_HK, manifest_url=URL
            )
        },
    )


def _seed_cache(gd_home) -> RegistryCache:
    cache = RegistryCache(gd_home / "cache")
    body = (FIX / "manifests" / "64.raw").read_text(encoding="utf-8")
    cache.manifest_put(64, url=URL, status=200, body=body)
    return cache


def test_stale_fallback_used_when_fetch_fails(gd_home):
    cache = _seed_cache(gd_home)
    out = refresh_manifests(_snapshot(), refresh_all=True, cache=cache, fetcher=FailingFetcher())
    assert len(out) == 1
    r = out[0]
    assert r.verification == "manifest_stale_cache"
    assert r.error is not None and r.error.startswith("stale_cache_fallback")
    # The cached body was properly re-normalized (labelled stale, not discarded)
    assert r.service_name == "Chutes"
    assert r.gamma is True and r.btauth is True and r.balance_url


def test_no_cached_body_means_unreachable(gd_home):
    cache = RegistryCache(gd_home / "cache")
    out = refresh_manifests(_snapshot(), refresh_all=True, cache=cache, fetcher=FailingFetcher())
    assert out[0].verification == "unreachable"


def test_stale_fallback_not_used_for_different_url(gd_home):
    cache = _seed_cache(gd_home)
    snap = _snapshot()
    snap.services["64"].manifest_url = "https://api.chutes.ai/gamma/services-v2.json"
    out = refresh_manifests(snap, refresh_all=True, cache=cache, fetcher=FailingFetcher())
    assert out[0].verification == "unreachable"
