"""Local cache for registry snapshots, normalized services and raw manifests."""

from __future__ import annotations

import json
import time
from datetime import UTC
from pathlib import Path

from gammadesk import config
from gammadesk.registry.models import NormalizedService, RegistrySnapshot


class RegistryCache:
    def __init__(self, root: Path | None = None) -> None:
        self.root = Path(root) if root else config.cache_dir()
        self.root.mkdir(parents=True, exist_ok=True)

    # --- paths -----------------------------------------------------------------
    @property
    def snapshot_path(self) -> Path:
        return self.root / "registry.json"

    @property
    def normalized_path(self) -> Path:
        return self.root / "normalized.json"

    @property
    def manifests_dir(self) -> Path:
        d = self.root / "manifests"
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def meta_path(self) -> Path:
        return self.root / "meta.json"

    # --- snapshot ----------------------------------------------------------------
    def save_snapshot(self, snapshot: RegistrySnapshot) -> None:
        self.snapshot_path.write_text(
            snapshot.model_dump_json(indent=1), encoding="utf-8"
        )

    def load_snapshot(self) -> RegistrySnapshot | None:
        if not self.snapshot_path.exists():
            return None
        try:
            return RegistrySnapshot.model_validate_json(
                self.snapshot_path.read_text(encoding="utf-8")
            )
        except Exception:
            return None

    # --- normalized ----------------------------------------------------------------
    def save_normalized(self, services: list[NormalizedService]) -> None:
        payload = [s.model_dump(mode="json") for s in services]
        self.normalized_path.write_text(json.dumps(payload, indent=1), encoding="utf-8")

    def load_normalized(self) -> list[NormalizedService]:
        if not self.normalized_path.exists():
            return []
        try:
            raw = json.loads(self.normalized_path.read_text(encoding="utf-8"))
            return [NormalizedService.model_validate(x) for x in raw]
        except Exception:
            return []

    def find_service(self, target: str | int) -> NormalizedService | None:
        """Resolve a normalized service by netuid or name substring."""
        services = self.load_normalized()
        try:
            nid = int(target)
            for s in services:
                if s.netuid == nid:
                    return s
            return None
        except (TypeError, ValueError):
            pass
        needle = str(target).strip().lower()
        for s in services:
            if s.display_name.lower() == needle:
                return s
        for s in services:
            if needle in s.display_name.lower() or (
                s.subnet_name and needle in s.subnet_name.lower()
            ):
                return s
        return None

    # --- raw manifests ---------------------------------------------------------------
    def manifest_get(self, netuid: int) -> dict | None:
        p = self.manifests_dir / f"{netuid}.json"
        if not p.exists():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return None

    def manifest_put(
        self,
        netuid: int,
        *,
        url: str,
        status: int | None,
        body: str | None,
        etag: str | None = None,
        last_modified: str | None = None,
    ) -> None:
        p = self.manifests_dir / f"{netuid}.json"
        p.write_text(
            json.dumps(
                {
                    "url": url,
                    "status": status,
                    "etag": etag,
                    "last_modified": last_modified,
                    "fetched_at": int(time.time()),
                    "body": body,
                }
            ),
            encoding="utf-8",
        )

    # --- meta ---------------------------------------------------------------------
    def load_meta(self) -> dict:
        if self.meta_path.exists():
            try:
                return json.loads(self.meta_path.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def set_meta(self, **kv) -> None:
        meta = self.load_meta()
        meta.update(kv)
        self.meta_path.write_text(json.dumps(meta, indent=1), encoding="utf-8")


def is_stale(iso_timestamp: str | None, max_age_seconds: int) -> bool:
    """True when the ISO timestamp is missing, unparseable, or older than max_age."""
    if not iso_timestamp:
        return True
    try:
        from datetime import datetime

        ts = datetime.strptime(iso_timestamp, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=UTC
        )
        return (datetime.now(UTC) - ts).total_seconds() > max_age_seconds
    except Exception:
        return True
