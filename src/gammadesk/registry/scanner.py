"""Registry scanner: on-chain `services` discovery + manifest refresh.

Async-first (concurrent chain reads) with a sequential sync fallback for
environments where the async client is unavailable.
"""

from __future__ import annotations

import asyncio
import inspect
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from gammadesk import config
from gammadesk.registry.cache import RegistryCache, is_stale
from gammadesk.registry.fetcher import FetchResult, HttpFetcher
from gammadesk.registry.models import (
    VERIFICATION_OK,
    VERIFICATION_PARTIAL,
    VERIFICATION_STALE,
    NormalizedService,
    RegistrySnapshot,
    ServiceEntry,
)
from gammadesk.registry.normalizer import normalize_service, utc_now_iso
from gammadesk.utils.errors import NetworkError, ValidationError
from gammadesk.utils.logging import logger

Progress = Callable[[str], None] | None


def _emit(progress: Progress, msg: str) -> None:
    if progress:
        progress(msg)


async def _maybe_await(v):
    if inspect.isawaitable(v):
        return await v
    return v


def _entries_from_services(services_map: object) -> dict[str, dict]:
    """Normalize the raw `services` read result into {hotkey: {url, owner}}."""
    if not isinstance(services_map, dict):
        try:
            services_map = vars(services_map)  # type: ignore[arg-type]
        except Exception:
            return {}
    out: dict[str, dict] = {}
    for hk, val in services_map.items():
        if isinstance(val, dict):
            out[str(hk)] = val
        else:
            try:
                out[str(hk)] = dict(vars(val))
            except Exception:
                # Per-entry isolation: one malformed entry must not abort the scan.
                continue  # nosec B112
    return out


def _entry_from_services(netuid: int, result: object) -> ServiceEntry | None:
    """First published service entry for a netuid, or None when nothing is published."""
    entries = _entries_from_services(result)
    if not entries:
        return None
    hotkey, meta = next(iter(entries.items()))
    if len(entries) > 1:
        logger.debug("netuid %s publishes %d service entries; using first", netuid, len(entries))
    return ServiceEntry(
        netuid=netuid,
        service_hotkey=hotkey,
        manifest_url=str(meta.get("url") or ""),
        owner_flag=meta.get("owner"),
    )


async def _scan_async(network: str, include_names: bool, concurrency: int) -> RegistrySnapshot:
    import bittensor as bt

    out = RegistrySnapshot(scanned_at=utc_now_iso())
    async with bt.Subtensor(network) as client:
        try:
            blk = client.block
            blk = blk() if callable(blk) else blk
            out.block = int(await _maybe_await(blk))
        except Exception:
            try:
                blk = client.finalized_block
                blk = blk() if callable(blk) else blk
                out.block = int(await _maybe_await(blk))
            except Exception:
                out.block = None
        infos = await _maybe_await(client.subnets.all())
        out.subnet_count = len(infos)

        sem = asyncio.Semaphore(concurrency)

        async def read_services(netuid: int):
            async with sem:
                try:
                    res = await _maybe_await(client.read("services", netuid=netuid))
                    return netuid, res, None
                except Exception as exc:  # per-netuid isolation
                    return netuid, None, f"{type(exc).__name__}: {str(exc)[:80]}"

        results = await asyncio.gather(*[read_services(i.netuid) for i in infos])
        failed_reads = sum(1 for _nid, _res, err in results if err)
        if failed_reads:
            logger.warning(
                "services read failed for %d of %d netuids (per-netuid isolation)", failed_reads, len(infos)
            )

        service_netuids: list[int] = []
        for netuid, res, err in results:
            if err:
                continue
            entry = _entry_from_services(netuid, res)
            if entry is None:
                continue
            service_netuids.append(netuid)
            out.services[str(netuid)] = entry

        if include_names and service_netuids:
            sem_names = asyncio.Semaphore(6)

            async def get_name(netuid: int):
                async with sem_names:
                    try:
                        mg = await _maybe_await(client.subnets.metagraph(netuid))
                        return netuid, getattr(mg, "name", None)
                    except Exception:
                        return netuid, None

            for netuid, name in await asyncio.gather(*[get_name(n) for n in service_netuids]):
                ent = out.services.get(str(netuid))
                if ent is not None and name:
                    ent.subnet_name = str(name)

        try:
            out.tao_usd_price = await _maybe_await(client.read("tao_usd_price"))
        except Exception:
            out.tao_usd_price = None
    return out


def _scan_sync(network: str, include_names: bool) -> RegistrySnapshot:
    import bittensor as bt

    out = RegistrySnapshot(scanned_at=utc_now_iso())
    sub = bt.Subtensor(network)
    try:
        out.block = int(sub.block)
    except Exception:
        out.block = None
    infos = sub.subnets.all()
    out.subnet_count = len(infos)
    failed_reads = 0
    for info in infos:
        nid = info.netuid
        try:
            res = sub.read("services", netuid=nid)
        except Exception:
            failed_reads += 1
            # Per-netuid isolation: transient read errors must not abort the scan.
            continue
        entry = _entry_from_services(nid, res)
        if entry is None:
            continue
        out.services[str(nid)] = entry
    if failed_reads:
        logger.warning(
            "services read failed for %d of %d netuids (per-netuid isolation)", failed_reads, len(infos)
        )
    if include_names:
        for ent in out.services.values():
            try:
                mg = sub.subnets.metagraph(ent.netuid)
                ent.subnet_name = getattr(mg, "name", None)
            except Exception:
                # Names are cosmetic; a failed lookup leaves subnet_name None.
                pass  # nosec B110
    try:
        out.tao_usd_price = sub.read("tao_usd_price")
    except Exception:
        out.tao_usd_price = None
    return out


def scan_registry(network: str, *, include_names: bool = True, use_async: bool = True) -> RegistrySnapshot:
    """Scan the live finney `services` registry. Read-only; no wallet required."""
    last_err: Exception | None = None
    if use_async:
        try:
            return asyncio.run(_scan_async(network, include_names, concurrency=12))
        except Exception as exc:
            last_err = exc
            logger.warning("async scan failed (%s); falling back to sync scan", type(exc).__name__)
    try:
        return _scan_sync(network, include_names)
    except Exception as exc:
        raise NetworkError(
            f"On-chain registry scan failed: {type(exc).__name__}: {str(exc)[:160]}"
            + (f" (async also failed: {last_err})" if last_err else ""),
            remediation="Check connectivity to finney (BT_NETWORK) and retry, or run `gammadesk discover --offline` with a cached snapshot.",
        ) from exc


def _stale_fallback(
    entry: ServiceEntry, cached: dict | None, res: FetchResult
) -> NormalizedService | None:
    """Last-known-good fallback: serve the cached manifest body, clearly labelled.

    Only used when the live fetch failed (error or non-200) and a cached body
    for the same URL exists. The result is re-normalized from the cached body
    and marked `manifest_stale_cache` — never presented as fresh data.
    """
    if not cached or cached.get("status") != 200 or cached.get("body") is None:
        return None
    if cached.get("url") != entry.manifest_url:
        return None
    cached_res = FetchResult(
        url=entry.manifest_url,
        status=200,
        final_url=cached.get("url"),
        body=cached["body"].encode("utf-8"),
        etag=cached.get("etag"),
        last_modified=cached.get("last_modified"),
    )
    norm = normalize_service(entry, cached_res)
    if norm.verification not in (VERIFICATION_OK, VERIFICATION_PARTIAL):
        return None
    reason = res.error or f"http_{res.status}"
    norm.verification = VERIFICATION_STALE
    norm.error = f"stale_cache_fallback:{reason}"[:200]
    return norm


def refresh_manifests(
    snapshot: RegistrySnapshot,
    *,
    refresh_all: bool = False,
    cache: RegistryCache | None = None,
    concurrency: int = 8,
    fetcher: HttpFetcher | None = None,
    progress: Progress = None,
) -> list[NormalizedService]:
    """Fetch/normalize manifests for every on-chain service entry.

    Respects a 6h manifest freshness window unless refresh_all; sends
    conditional requests; never raises on individual manifest failures.
    """
    cache = cache or RegistryCache()
    fetcher = fetcher or HttpFetcher()
    previous = {s.netuid: s for s in cache.load_normalized()}
    entries = list(snapshot.services.values())

    def work(entry: ServiceEntry) -> NormalizedService:
        nid = entry.netuid
        cached = cache.manifest_get(nid)
        prev = previous.get(nid)
        if (
            not refresh_all
            and prev is not None
            and prev.manifest_url == entry.manifest_url
            and cached is not None
            and cached.get("status") == 200
            and cached.get("body") is not None
        ):
            age = int(time.time()) - int(cached.get("fetched_at", 0))
            if age < config.DEFAULT_MANIFEST_MAX_AGE_SECONDS:
                prev.last_checked = prev.last_checked or utc_now_iso()
                return prev
        conditional = (
            (not refresh_all)
            and cached is not None
            and cached.get("url") == entry.manifest_url
            and (cached.get("etag") is not None or cached.get("last_modified") is not None)
        )
        res = fetcher.fetch(
            entry.manifest_url,
            etag=(cached or {}).get("etag") if conditional else None,
            last_modified=(cached or {}).get("last_modified") if conditional else None,
        )
        if res.not_modified and cached is not None and cached.get("body") is not None:
            body = cached["body"].encode("utf-8")
            res = FetchResult(
                url=entry.manifest_url,
                status=200,
                final_url=cached.get("url"),
                body=body,
                etag=cached.get("etag"),
                last_modified=cached.get("last_modified"),
                elapsed_ms=res.elapsed_ms,
            )
            cache.manifest_put(
                nid,
                url=entry.manifest_url,
                status=200,
                body=cached["body"],
                etag=cached.get("etag"),
                last_modified=cached.get("last_modified"),
            )
            return normalize_service(entry, res)
        if res.status == 200 and res.body is not None:
            cache.manifest_put(
                nid,
                url=entry.manifest_url,
                status=200,
                body=res.body.decode("utf-8", "replace"),
                etag=res.etag,
                last_modified=res.last_modified,
            )
            return normalize_service(entry, res)
        stale = _stale_fallback(entry, cached, res)
        if stale is not None:
            return stale
        return normalize_service(entry, res)

    _emit(progress, f"fetching {len(entries)} service manifests ...")
    if not entries:
        cache.save_normalized([])
        return []
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        results = list(ex.map(work, entries))
    results.sort(key=lambda s: s.netuid)
    cache.save_normalized(results)
    cache.set_meta(last_manifest_refresh=int(time.time()))
    return results


@dataclass
class Discovery:
    snapshot: RegistrySnapshot
    normalized: list[NormalizedService]
    notes: list[str] = field(default_factory=list)
    from_cache: bool = False


def discover(
    network: str,
    *,
    refresh: bool = False,
    offline: bool = False,
    include_names: bool = True,
    cache: RegistryCache | None = None,
    progress: Progress = None,
) -> Discovery:
    """Full discovery flow: on-chain registry + manifests (or cached snapshot)."""
    cache = cache or RegistryCache()
    notes: list[str] = []

    if offline:
        snap = cache.load_snapshot()
        norm = cache.load_normalized()
        if snap is None:
            raise ValidationError(
                "No cached registry snapshot found.",
                remediation="Run `gammadesk discover` with network access first (creates ~/.gammadesk/cache).",
            )
        notes.append(f"offline: cached snapshot from {snap.scanned_at} (NOT live)")
        return Discovery(snapshot=snap, normalized=norm, notes=notes, from_cache=True)

    snap = cache.load_snapshot()
    from_cache = True
    if snap is None or refresh or is_stale(snap.scanned_at, config.DEFAULT_CACHE_MAX_AGE_SECONDS):
        _emit(progress, "scanning on-chain services registry ...")
        snap = scan_registry(network, include_names=include_names)
        cache.save_snapshot(snap)
        from_cache = False
        notes.append(f"live scan at block {snap.block} ({snap.scanned_at})")
    else:
        notes.append(f"cached snapshot from {snap.scanned_at} (use --refresh to re-scan on-chain)")

    _emit(progress, "refreshing manifests where stale ...")
    normalized = refresh_manifests(snap, refresh_all=refresh, cache=cache, progress=progress)
    return Discovery(snapshot=snap, normalized=normalized, notes=notes, from_cache=from_cache)


