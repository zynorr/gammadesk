"""CLI tests for the gated `gammadesk call` commands (offline, no wallet keys)."""

from __future__ import annotations

from decimal import Decimal

from typer.testing import CliRunner

from gammadesk.cli.commands import app
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.models import NormalizedService, RegistrySnapshot, ServiceEntry

runner = CliRunner()

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"
CHUTES_HK = "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV"
USER_HK = "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s"


def _seed(gd_home) -> None:
    cache = RegistryCache(gd_home / "cache")
    cache.save_snapshot(
        RegistrySnapshot(
            scanned_at="2026-12-21T00:00:00Z",
            block=9770000,
            subnet_count=143,
            services={
                "22": ServiceEntry(
                    netuid=22, subnet_name="Desearch", service_hotkey=DESEARCH_HK,
                    manifest_url="https://www.desearch.ai/services.json", owner_flag=True,
                ),
                "64": ServiceEntry(
                    netuid=64, subnet_name="Chutes", service_hotkey=CHUTES_HK,
                    manifest_url="https://api.chutes.ai/gamma/services.json", owner_flag=True,
                ),
            },
        )
    )
    cache.save_normalized(
        [
            NormalizedService(
                netuid=22, subnet_name="Desearch", service_name="Desearch",
                service_hotkey=DESEARCH_HK, manifest_url="https://www.desearch.ai/services.json",
                category="search", gamma=True, btauth=True,
                balance_url="https://api.desearch.ai/desearch/balance",
                verification="manifest_ok", last_checked="2026-12-21T00:00:00Z",
            ),
            NormalizedService(
                netuid=64, subnet_name="Chutes", service_name="Chutes",
                service_hotkey=CHUTES_HK, manifest_url="https://api.chutes.ai/gamma/services.json",
                category="inference", gamma=True, btauth=True,
                balance_url="https://api.chutes.ai/gamma/balance",
                verification="manifest_ok", last_checked="2026-12-21T00:00:00Z",
            ),
        ]
    )


class _FakeHotkey:
    ss58_address = USER_HK


class _FakeWallet:
    hotkey = _FakeHotkey()


def _patch_wallet(monkeypatch) -> None:
    from gammadesk.cli import cmd_call

    monkeypatch.setattr(cmd_call, "selected_wallet_or_fail", lambda: _FakeWallet())


def test_call_desearch_dry_run(gd_home, monkeypatch):
    _seed(gd_home)
    _patch_wallet(monkeypatch)
    from gammadesk.services.desearch import DesearchAdapter

    monkeypatch.setattr(DesearchAdapter, "web_search_unit_cost_usd", lambda self: Decimal("0.001"))

    r = runner.invoke(app, [
        "call", "desearch", "web", "--query", "bittensor tao",
        "--max-cost-usd", "0.05", "--dry-run",
    ])
    assert r.exit_code == 0, r.output
    assert "DRY RUN" in r.output and "NOT EXECUTED" in r.output
    assert "/web?query=bittensor%20tao" in r.output
    assert "paid_api_call" in r.output and "desearch.web_search" in r.output


def test_call_desearch_refused_without_authorization(gd_home, monkeypatch):
    _seed(gd_home)
    _patch_wallet(monkeypatch)
    r = runner.invoke(app, [
        "call", "desearch", "web", "--query", "x", "--max-cost-usd", "0.05",
    ])
    assert r.exit_code == 4, r.output
    assert "No paid request was sent" in r.output


def test_call_chutes_dry_run(gd_home, monkeypatch):
    _seed(gd_home)
    _patch_wallet(monkeypatch)
    r = runner.invoke(app, [
        "call", "chutes", "chat", "--model", "m1", "--message", "hello",
        "--max-cost-usd", "0.02", "--dry-run",
    ])
    assert r.exit_code == 0, r.output
    assert "chutes.chat_completions" in r.output
    assert "https://llm.chutes.ai/v1/chat/completions" in r.output
