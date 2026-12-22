"""CLI output style: structured sections, escaped untrusted text, no ANSI leaks."""

from __future__ import annotations

from typer.testing import CliRunner

from gammadesk.cli.commands import app
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.models import NormalizedService, RegistrySnapshot, ServiceEntry

runner = CliRunner()

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"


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
                )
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
            )
        ]
    )


def test_services_output_is_structured_and_plain_when_piped(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["services"])
    assert r.exit_code == 0, r.output
    assert "Paid services (1)" in r.output
    assert "Desearch" in r.output
    assert "[" not in r.output  # non-tty output carries no ANSI escapes


def test_show_has_sections_and_no_long_dashes(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["show", "22"])
    assert r.exit_code == 0, r.output
    for section in ("Identity", "Payments and authentication", "Next commands"):
        assert section in r.output
    assert "publisher on-chain match" in r.output
    assert "—" not in r.output
    assert "[" not in r.output


def test_show_escapes_hostile_manifest_text(gd_home):
    _seed(gd_home)
    cache = RegistryCache(gd_home / "cache")
    services = cache.load_normalized()
    services[0].service_name = "[bold red]evil[/bold red]"
    services[0].description = "[link=http://x]click[/link]"
    cache.save_normalized(services)
    r = runner.invoke(app, ["show", "22"])
    assert r.exit_code == 0, r.output
    assert "[bold red]evil[/bold red]" in r.output
    assert "[link=http://x]click[/link]" in r.output


def test_doctor_offline_is_plain_when_piped(gd_home):
    r = runner.invoke(app, ["doctor", "--offline"])
    assert r.exit_code == 0, r.output
    assert "[" not in r.output


def test_doctor_groups_output_by_category(gd_home):
    r = runner.invoke(app, ["doctor", "--offline"])
    assert r.exit_code == 0, r.output
    lines = [line.strip() for line in r.output.splitlines()]
    for group in ("Environment", "SDK", "Wallet", "Network"):
        assert lines.count(group) == 1  # one heading line per group
    assert "gammadesk doctor" in r.output
    assert "OK" in r.output


def test_ledger_uses_short_verification_labels(gd_home):
    from gammadesk.ledger.recorder import LedgerRecorder

    rec = LedgerRecorder()
    rec.record_http_call(
        service="Desearch",
        netuid=22,
        operation="balance",
        http_status=200,
        latency_ms=12,
        service_hotkey="5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP",
        user_hotkey="5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s",
        verification="signed_hotkey_echo",
        notes=None,
    )
    r = runner.invoke(app, ["ledger"])
    assert r.exit_code == 0, r.output
    assert "hotkey-echo" in r.output
    assert "signed_hotkey_echo" not in r.output


def test_narrow_services_use_compact_lines(gd_home, monkeypatch):
    _seed(gd_home)
    from gammadesk.cli.formatting import console

    monkeypatch.setattr(console, "width", 40)
    r = runner.invoke(app, ["services"])
    assert r.exit_code == 0, r.output
    assert "Desearch" in r.output
    assert "Paid services (" not in r.output  # compact list, not a table


def test_narrow_doctor_uses_compact_rows(gd_home, monkeypatch):
    from gammadesk.cli.formatting import console

    monkeypatch.setattr(console, "width", 40)
    r = runner.invoke(app, ["doctor", "--offline"])
    assert r.exit_code == 0, r.output
    assert "Environment" in r.output and "OK" in r.output


def test_narrow_ledger_uses_compact_lines(gd_home, monkeypatch):
    from gammadesk.cli.formatting import console
    from gammadesk.ledger.recorder import LedgerRecorder

    rec = LedgerRecorder()
    rec.record_http_call(
        service="Desearch", netuid=22, operation="balance", http_status=200, latency_ms=12,
        service_hotkey="k", user_hotkey="u", verification="signed_hotkey_echo", notes=None,
    )
    monkeypatch.setattr(console, "width", 40)
    r = runner.invoke(app, ["ledger"])
    assert r.exit_code == 0, r.output
    assert "Desearch" in r.output and "hotkey-echo" in r.output
    assert "Ledger - last" not in r.output