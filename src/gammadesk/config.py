"""Configuration and local state paths for GammaDesk.

All state lives under GAMMADESK_HOME (default ~/.gammadesk):
    config.json          selected network / wallet / hotkey
    cache/registry.json  last on-chain services registry snapshot
    cache/normalized.json normalized service catalog
    cache/manifests/     raw manifest cache (etag / last-modified aware)
    ledger.db            SQLite usage ledger
    authorization.json   wallet-owner financial authorization (absent by default)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from gammadesk import PINNED_SDK_VERSION, __version__

VERSION = __version__
PINNED_SDK = PINNED_SDK_VERSION
DEFAULT_NETWORK = "finney"
DEFAULT_CACHE_MAX_AGE_SECONDS = 3600  # 1 hour: on-chain registry staleness
DEFAULT_MANIFEST_MAX_AGE_SECONDS = 6 * 3600  # 6 hours: manifest staleness


def home_dir() -> Path:
    """GammaDesk state directory (created on demand)."""
    override = os.environ.get("GAMMADESK_HOME")
    base = Path(override).expanduser() if override else Path.home() / ".gammadesk"
    base.mkdir(parents=True, exist_ok=True)
    return base


def cache_dir() -> Path:
    p = home_dir() / "cache"
    p.mkdir(parents=True, exist_ok=True)
    return p


def ledger_path() -> Path:
    return home_dir() / "ledger.db"


def config_path() -> Path:
    return home_dir() / "config.json"


def authorization_path() -> Path:
    """Wallet-owner authorization for real financial execution.

    Absent by default. GammaDesk NEVER creates it automatically.
    """
    return home_dir() / "authorization.json"


def load_config() -> dict:
    p = config_path()
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            # Corrupt config.json falls back to empty defaults (no secrets stored).
            pass  # nosec B110
    return {}


def save_config(cfg: dict) -> None:
    p = config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def selected_network() -> str:
    """Precedence: BT_NETWORK env > config file > default finney."""
    env_net = os.environ.get("BT_NETWORK")
    if env_net:
        return env_net
    return load_config().get("network") or DEFAULT_NETWORK
