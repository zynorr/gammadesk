"""Service adapter registry: resolve a normalized service to its adapter."""

from __future__ import annotations

from gammadesk.registry.cache import RegistryCache
from gammadesk.services.base import BaseServiceAdapter
from gammadesk.services.chutes import ChutesAdapter
from gammadesk.services.desearch import DesearchAdapter
from gammadesk.services.engy import EngyAdapter
from gammadesk.services.generic import ManifestBalanceAdapter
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

#: Manifest-complete services whose standard gamma balance endpoint was verified with a
#: signed btauth/1 GET on 2026-12-22 (HTTP 200 and the signing hotkey echoed back).
#: Value: True when the provider expects ``?hotkey=<ss58>`` inside the signed path.
#: These need no service-specific class; ``ManifestBalanceAdapter`` uses the manifest.
GENERIC_BALANCE_NETUIDS: dict[int, bool] = {
    19: True,   # blockmachine
    23: True,   # Trishool
    24: True,   # ms.computer sandboxes
    26: True,   # Pocket
    34: False,  # Yugos (bare path)
    51: True,   # Lium
    67: False,  # Harnyx Research (bare path)
    76: True,   # Ormas
    81: True,   # Reliquary
    85: True,   # VIDAIO
    90: True,   # KubeTEE
    91: True,   # Ephemeris
    94: True,   # Cathedral
    105: True,  # Beam
    116: True,  # Carbon Subnet 116
    118: True,  # Ditto
    127: True,  # Zils
    130: True,  # Atlasbox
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


def supports_balance(svc) -> bool:
    """True when GammaDesk has a balance-capable adapter for this service."""
    return adapter_key_for(svc) is not None or getattr(svc, "netuid", None) in GENERIC_BALANCE_NETUIDS


def build_adapter_for_service(
    svc,
    *,
    wallet=None,
    recorder=None,
) -> BaseServiceAdapter:
    """Adapter for a NormalizedService: named adapter first, then the manifest-driven one."""
    key = adapter_key_for(svc)
    if key is not None:
        return ADAPTERS[key](svc, wallet=wallet, recorder=recorder)
    uses_query = GENERIC_BALANCE_NETUIDS.get(getattr(svc, "netuid", None))
    if uses_query is not None:
        return ManifestBalanceAdapter(
            svc, wallet=wallet, recorder=recorder, uses_hotkey_query=uses_query
        )
    raise NotSupportedError(
        f"No GammaDesk adapter for '{svc.display_name}' (SN{svc.netuid}).",
        remediation=(
            "Supported: desearch(22), chutes(64), saygm(28), engy(53), hippius(75), targon(4) "
            "plus the manifest-verified gamma balance services listed in docs/services.md."
        ),
    )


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
    return build_adapter_for_service(svc, wallet=wallet, recorder=recorder)
