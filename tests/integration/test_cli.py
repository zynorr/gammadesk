"""Offline CLI tests using an isolated GAMMADESK_HOME and a seeded cache."""

from __future__ import annotations

from typer.testing import CliRunner

from gammadesk.cli.commands import app
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.models import NormalizedService, RegistrySnapshot, ServiceEntry

runner = CliRunner()

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"
CHUTES_HK = "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV"
WEIR_HK = "5Ec48Jz5mS7J64p6c8uZ1yqU4m9kP1n9o2WwJxVYq3R9xVd2"


def _seed(gd_home):
    cache = RegistryCache(gd_home / "cache")
    snap = RegistrySnapshot(
        scanned_at="2026-12-21T00:00:00Z",
        block=9770000,
        subnet_count=143,
        services={
            "22": ServiceEntry(netuid=22, subnet_name="Desearch", service_hotkey=DESEARCH_HK, manifest_url="https://www.desearch.ai/services.json", owner_flag=True),
            "64": ServiceEntry(netuid=64, subnet_name="Chutes", service_hotkey=CHUTES_HK, manifest_url="https://api.chutes.ai/gamma/services.json", owner_flag=True),
        },
    )
    cache.save_snapshot(snap)
    cache.save_normalized(
        [
            NormalizedService(
                netuid=22, subnet_name="Desearch", service_name="Desearch", service_hotkey=DESEARCH_HK,
                manifest_url="https://www.desearch.ai/services.json", category="search",
                gamma=True, btauth=True, balance_url="https://api.desearch.ai/desearch/balance",
                publisher_onchain_match=True, verification="manifest_ok",
                last_checked="2026-12-21T00:00:00Z",
            ),
            NormalizedService(
                netuid=64, subnet_name="Chutes", service_name="Chutes", service_hotkey=CHUTES_HK,
                manifest_url="https://api.chutes.ai/gamma/services.json", category="inference",
                gamma=True, btauth=True, balance_url="https://api.chutes.ai/gamma/balance",
                publisher_onchain_match=True, verification="manifest_ok",
                last_checked="2026-12-21T00:00:00Z",
            ),
            NormalizedService(
                netuid=36, subnet_name="Weir", service_name=None, service_hotkey=WEIR_HK,
                manifest_url="https://weircompute.com/gamma/weir.json",
                verification="html_not_manifest", last_checked="2026-12-21T00:00:00Z",
            ),
        ]
    )
    return cache


def test_version():
    r = runner.invoke(app, ["--version"])
    assert r.exit_code == 0
    assert "gammadesk 0.1.0" in r.output


def test_discover_offline(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["discover", "--offline"])
    assert r.exit_code == 0, r.output
    assert "Desearch" in r.output
    assert "cached snapshot" in r.output


def test_services_and_show(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["services"])
    assert r.exit_code == 0 and "Chutes" in r.output
    r = runner.invoke(app, ["show", "22"])
    assert r.exit_code == 0 and "Desearch" in r.output and DESEARCH_HK in r.output
    # Regression (Phase 3.7): kv_panel escapes values, so pre-markup strings like
    # yn()'s "[green]yes[/green]" leaked literally into show output.
    assert "publisher on-chain match" in r.output
    assert "[green]" not in r.output and "[bold]" not in r.output
    r = runner.invoke(app, ["show", "desearch"])
    assert r.exit_code == 0 and "Desearch" in r.output


def test_balance_requires_wallet(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["balance", "desearch"])
    assert r.exit_code == 2
    assert "wallet" in r.output.lower()


def test_unknown_service(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["show", "9999"])
    assert r.exit_code == 2


def test_ledger_empty_and_reconcile(gd_home):
    r = runner.invoke(app, ["ledger"])
    assert r.exit_code == 0 and "empty" in r.output.lower()
    r = runner.invoke(app, ["ledger", "--reconcile"])
    assert r.exit_code == 0


def test_gamma_validation_errors(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["gamma", "quote", "--netuid", "22", "--amount-tao", "abc"])
    assert r.exit_code == 2
    r = runner.invoke(app, ["gamma", "mint", "--netuid", "22", "--amount-tao", "0.01", "--dry-run"])
    assert r.exit_code == 2 and "wallet" in r.output.lower()


def test_doctor_offline(gd_home):
    r = runner.invoke(app, ["doctor", "--offline"])
    assert r.exit_code == 0, r.output
    assert "OK" in r.output


def test_console_export(gd_home, tmp_path):
    _seed(gd_home)
    out = tmp_path / "console"
    r = runner.invoke(app, ["console", "export", "--out", str(out)])
    assert r.exit_code == 0, r.output
    data = (out / "data.js").read_text(encoding="utf-8")
    assert data.startswith("window.GAMMADESK_DATA = ")
    assert "Desearch" in data
    assert "NOT live" in data


def test_balances_batch(gd_home, monkeypatch):
    _seed(gd_home)
    from gammadesk.cli import cmd_services
    from gammadesk.services import base as svc_base

    class FakeHotkey:
        ss58_address = "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s"

    class FakeWallet:
        hotkey = FakeHotkey()

    monkeypatch.setattr(cmd_services, "selected_wallet_or_fail", lambda: FakeWallet())
    monkeypatch.setattr(
        svc_base, "signed_headers", lambda *a, **k: {"X-Bittensor-Hotkey": FakeHotkey.ss58_address}
    )
    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)

    def fake_http(self, url, *, headers=None):
        body = {
            "hotkey": FakeHotkey.ss58_address,
            "credited_usd": "1.00",
            "used_usd": "0.25",
            "remaining_usd": "0.75",
        }
        return 200, body, 5, None

    monkeypatch.setattr(svc_base.BaseServiceAdapter, "_http_get", fake_http)

    r = runner.invoke(app, ["balances"])
    assert r.exit_code == 0, r.output
    assert "Desearch" in r.output and "Chutes" in r.output
    assert "1.00" in r.output and "0.75" in r.output
    assert "Weir" not in r.output  # no balance adapter for this service

    rj = runner.invoke(app, ["balances", "--json"])
    assert rj.exit_code == 0, rj.output
    assert "remaining_usd" in rj.output and "Desearch" in rj.output
