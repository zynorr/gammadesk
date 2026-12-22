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
