"""Loads the selected wallet through the official Bittensor SDK and exposes
public identity only (SS58 addresses). Private key material is never read,
printed or stored by GammaDesk."""

from __future__ import annotations

from gammadesk.utils.errors import ValidationError
from gammadesk.wallet import manager


def load_wallet(wallet_name: str | None = None, hotkey_name: str | None = None):
    """Return a ``bittensor.Wallet`` for the given or configured selection."""
    if wallet_name is None or hotkey_name is None:
        sel_w, sel_h = manager.get_selection()
        wallet_name = wallet_name or sel_w
        hotkey_name = hotkey_name or sel_h
    if not wallet_name or not hotkey_name:
        raise ValidationError(
            "No wallet selected.",
            remediation="Run `gammadesk wallet list` then `gammadesk wallet select <wallet> --hotkey <hotkey>`.",
        )
    import bittensor as bt

    return bt.Wallet(name=wallet_name, hotkey=hotkey_name)


def public_identity(wallet) -> dict:
    """Public addresses for display. Raises a helpful error if the hotkey
    file needs a password that is not available."""
    try:
        hotkey_ss58 = wallet.hotkey.ss58_address
    except Exception as exc:
        raise ValidationError(
            f"Could not load hotkey from wallet '{getattr(wallet, '_name', '?')}': {type(exc).__name__}",
            remediation="If the hotkey file is password protected, set BT_WALLET_PASSWORD in your environment for unattended signing.",
        ) from exc
    try:
        coldkey_ss58 = wallet.coldkeypub.ss58_address
    except Exception:
        coldkey_ss58 = None
    return {
        "wallet": getattr(wallet, "name", None) or getattr(wallet, "_name", None),
        "hotkey": getattr(wallet, "hotkey_str", None) or getattr(wallet, "_hotkey", None),
        "hotkey_ss58": hotkey_ss58,
        "coldkey_ss58": coldkey_ss58,
    }
