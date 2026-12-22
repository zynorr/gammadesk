"""Local wallet discovery and selection.

Only wallet/hotkey NAMES are read from disk here. Key material is loaded
exclusively through the official Bittensor SDK when signing is required.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from gammadesk import config
from gammadesk.utils.errors import ValidationError


def wallets_root() -> Path:
    override = os.environ.get("BT_WALLET_PATH")
    return Path(override).expanduser() if override else Path.home() / ".bittensor" / "wallets"


@dataclass
class WalletListing:
    wallet: str
    hotkeys: list[str] = field(default_factory=list)


def list_wallets() -> list[WalletListing]:
    """List wallet directories and hotkey names (names only, never contents)."""
    root = wallets_root()
    if not root.exists():
        return []
    out: list[WalletListing] = []
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        hotkeys: set[str] = set()
        hk_dir = d / "hotkeys"
        if hk_dir.is_dir():
            for f in hk_dir.iterdir():
                if f.is_file():
                    name = f.name
                    if name.endswith("pub.txt"):
                        name = name[: -len("pub.txt")]
                    hotkeys.add(name)
        out.append(WalletListing(wallet=d.name, hotkeys=sorted(hotkeys)))
    return out


def wallet_exists(wallet: str, hotkey: str) -> bool:
    """True when both names exist under the wallets root (names only)."""
    return any(hk.wallet == wallet and hotkey in hk.hotkeys for hk in list_wallets())


def get_selection() -> tuple[str | None, str | None]:
    cfg = config.load_config()
    return cfg.get("wallet"), cfg.get("hotkey")


def set_selection(wallet: str, hotkey: str) -> None:
    if not wallet_exists(wallet, hotkey):
        available = list_wallets()
        found = [w.wallet for w in available]
        raise ValidationError(
            f"Wallet/hotkey not found: {wallet}/{hotkey}",
            remediation=(
                "Use `gammadesk wallet list` to see local wallets "
                f"(found: {', '.join(found) if found else 'none'} under {wallets_root()})."
            ),
        )
    cfg = config.load_config()
    cfg["wallet"] = wallet
    cfg["hotkey"] = hotkey
    config.save_config(cfg)
