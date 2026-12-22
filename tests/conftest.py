"""Shared pytest fixtures. All offline; live tests are opt-in (RUN_LIVE=1)."""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture()
def gd_home(tmp_path, monkeypatch):
    """Isolated GammaDesk state directory per test."""
    home = tmp_path / "gdhome"
    home.mkdir()
    monkeypatch.setenv("GAMMADESK_HOME", str(home))
    return home


@pytest.fixture()
def fixtures_dir() -> Path:
    return FIXTURES


def fake_resolver(ip: str):
    """Return a resolver stub that resolves any host to ``ip``."""

    def _resolve(host, port, proto=None):
        family = 10 if ":" in ip else 2
        return [(family, 1, 6, "", (ip, 0))]

    return _resolve
