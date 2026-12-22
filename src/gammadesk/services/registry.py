"""Service adapter registry: resolve a normalized service to its adapter."""

from __future__ import annotations

from gammadesk.registry.cache import RegistryCache
from gammadesk.services.base import BaseServiceAdapter
from gammadesk.services.chutes import ChutesAdapter
from gammadesk.services.desearch import DesearchAdapter
from gammadesk.services.engy import EngyAdapter
from gammadesk.services.hippius import HippiusAdapter
from gammadesk.services.saygm import SayGMAdapter
from gammadesk.services.targon import TargonAdapter
from gammadesk.utils.errors import NotSupportedError, ValidationError

ADAPTERS: dict[str, type[BaseServiceAdapter]] = {
    "desearch": DesearchAdapter,
    "chutes": ChutesAdapter,
    "saygm": SayGMAdapter,
    "engy": EngyAdapter,
    "hippius": HippiusAdapter,
    "targon": TargonAdapter,
}

#: Stable netuid -> adapter key mapping for the six validated services.
NETUID_TO_ADAPTER = {
    22: "desearch",
    64: "chutes",
    28: "saygm",
    53: "engy",
    75: "hippius",
    4: "targon",
}


def adapter_key_for(svc) -> str | None:
    key = NETUID_TO_ADAPTER.get(getattr(svc, "netuid", None))
    if key:
        return key
    text = f"{getattr(svc, 'display_name', '')} {getattr(svc, 'subnet_name', '')}".lower()
    for k in ADAPTERS:
        if k in text:
            return k
    return None


def build_adapter(
    target: str | int,
    cache: RegistryCache,
    *,
    wallet=None,
    recorder=None,
) -> BaseServiceAdapter:
    svc = cache.find_service(target)
    if svc is None:
        raise ValidationError(
            f"Unknown service: {target!r}",
            remediation="Run `gammadesk discover` to refresh the registry cache, then `gammadesk services`.",
        )
    key = adapter_key_for(svc)
    if key is None:
        raise NotSupportedError(
            f"No GammaDesk adapter for '{svc.display_name}' (SN{svc.netuid}).",
            remediation="Supported adapters: desearch(22), chutes(64), saygm(28), engy(53), hippius(75), targon(4).",
        )
    return ADAPTERS[key](svc, wallet=wallet, recorder=recorder)
