"""Read-only gamma chain state (deposits, spending aggregates, oracle, flags)."""

from __future__ import annotations

from decimal import Decimal

from gammadesk.utils.logging import logger


def open_subtensor(network: str, policy=None):
    """Open a Subtensor client (optionally policy-bound). Read-only here."""
    import bittensor as bt

    if policy is not None:
        return bt.Subtensor(network, policy=policy)
    return bt.Subtensor(network)


def _str_or_none(v) -> str | None:
    if v is None:
        return None
    return str(v)


def read_gamma_enabled(sub, netuid: int) -> bool:
    hp = sub.read("subnet_hyperparameters", netuid=netuid)
    d = hp if isinstance(hp, dict) else vars(hp)
    return bool(d.get("gamma_enabled"))


def read_deposit(sub, netuid: int, hotkey_ss58: str) -> str | None:
    val = sub.read("gamma_deposit", netuid=netuid, hotkey_ss58=hotkey_ss58)
    return _str_or_none(val)


def read_spent(sub, netuid: int, service_hotkey_ss58: str, hotkey_ss58: str) -> str:
    """Aggregate gamma spent by hotkey at a service (NOT per-request)."""
    val = sub.read(
        "gamma_spent",
        netuid=netuid,
        service_hotkey_ss58=service_hotkey_ss58,
        hotkey_ss58=hotkey_ss58,
    )
    return str(val)


def read_balances(sub, coldkey_ss58: str) -> list[str]:
    val = sub.read("gamma_balances", coldkey_ss58=coldkey_ss58)
    if val is None:
        return []
    if isinstance(val, (list, tuple)):
        return [str(x) for x in val]
    return [str(val)]


def read_deposits(sub, coldkey_ss58: str) -> list[str]:
    val = sub.read("gamma_deposits", coldkey_ss58=coldkey_ss58)
    if val is None:
        return []
    if isinstance(val, (list, tuple)):
        return [str(x) for x in val]
    return [str(val)]


def read_tao_usd_price(sub) -> dict | None:
    try:
        p = sub.read("tao_usd_price")
        if p is None:
            return None
        d = p if isinstance(p, dict) else vars(p)
        return {k: _str_or_none(v) for k, v in d.items()}
    except Exception as exc:
        logger.debug("tao_usd_price read failed: %s", exc)
        return None


def read_block(sub) -> int | None:
    try:
        return int(sub.block)
    except Exception:
        return None


def decimal_or_none(s: str | None) -> Decimal | None:
    if s is None:
        return None
    import re

    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return Decimal(m.group(0)) if m else None
