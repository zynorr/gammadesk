"""--json error contract: one JSON document on stdout, a note on stderr, exit codes kept."""

from __future__ import annotations

import json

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


def _error_document(result) -> dict:
    """stdout must be exactly one JSON document with an error object; stderr carries a note."""
    payload = json.loads(result.stdout)
    assert set(payload) == {"error"}
    err = payload["error"]
    assert set(err) == {"type", "message", "remediation", "exit_code"}
    assert result.stderr.strip()  # human note, not on stdout
    return err


def test_json_validation_error_is_single_document(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["show", "9999", "--json"])
    assert r.exit_code == 2, r.output
    err = _error_document(r)
    assert err["type"] == "ValidationError"
    assert err["exit_code"] == 2
    assert "Service not found" in err["message"]
    assert "ValidationError" in r.stderr
    assert "Traceback" not in r.stdout


def test_json_balance_failure_has_no_partial_payload(gd_home, monkeypatch):
    _seed(gd_home)
    from gammadesk.cli import cmd_services
    from gammadesk.services import base as svc_base

    class Hotkey:
        ss58_address = USER_HK

    class Wallet:
        hotkey = Hotkey()

    monkeypatch.setattr(cmd_services, "selected_wallet_or_fail", lambda: Wallet())
    monkeypatch.setattr(
        svc_base, "signed_headers", lambda *a, **k: {"X-Bittensor-Hotkey": USER_HK}
    )
    monkeypatch.setattr(svc_base, "ensure_safe_service_url", lambda url, **kw: url)
    monkeypatch.setattr(
        svc_base.BaseServiceAdapter,
        "_http_get",
        lambda *a, **k: (402, {"error": "insufficient_balance"}, 4, None),
    )

    r = runner.invoke(app, ["balance", "desearch", "--json"])
    assert r.exit_code == 3, r.output
    err = _error_document(r)
    assert err["type"] == "ServiceError"
    assert "balance request failed" in err["message"]
    assert "credited_usd" not in r.stdout  # no partial data payload before the error


def test_json_models_empty_is_an_error_not_empty_list(gd_home, monkeypatch):
    _seed(gd_home)
    from gammadesk.services.chutes import ChutesAdapter

    monkeypatch.setattr(ChutesAdapter, "models", lambda self: [])
    r = runner.invoke(app, ["models", "chutes", "--json"])
    assert r.exit_code == 3, r.output
    err = _error_document(r)
    assert err["type"] == "ServiceError"
    assert "no models" in err["message"]


def test_json_call_gate_refusal_is_json(gd_home, monkeypatch):
    _seed(gd_home)
    from gammadesk.cli import cmd_call

    class Hotkey:
        ss58_address = USER_HK

    class Wallet:
        hotkey = Hotkey()

    monkeypatch.setattr(cmd_call, "selected_wallet_or_fail", lambda: Wallet())
    r = runner.invoke(
        app, ["call", "desearch", "web", "--query", "x", "--max-cost-usd", "0.05", "--json"]
    )
    assert r.exit_code == 4, r.output
    err = _error_document(r)
    assert err["type"] == "FinancialAuthorizationRequired"
    assert "No paid request was sent" in err["message"]
    assert err["remediation"]


def test_json_success_path_is_unchanged(gd_home):
    _seed(gd_home)
    r = runner.invoke(app, ["services", "--json"])
    assert r.exit_code == 0, r.output
    rows = json.loads(r.stdout)
    assert isinstance(rows, list) and any(x["netuid"] == 22 for x in rows)
