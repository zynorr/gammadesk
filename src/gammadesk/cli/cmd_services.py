"""Service CLI commands: balance, models."""

from __future__ import annotations

import typer

from gammadesk.cli.common import get_cache, handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import add_safe_row, console, kv_panel, simple_table
from gammadesk.ledger.recorder import LedgerRecorder
from gammadesk.services.registry import build_adapter
from gammadesk.utils.errors import ServiceError


def register(app: typer.Typer) -> None:
    @app.command()
    @handle_errors
    def balance(
        service: str = typer.Argument(..., help="Service name or NetUID (e.g. desearch, 22)."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Signed btauth/1 balance lookup at a subnet service (free, read-only)."""
        cache = get_cache()
        wallet = selected_wallet_or_fail()
        recorder = LedgerRecorder()
        adapter = build_adapter(service, cache, wallet=wallet, recorder=recorder)
        res = adapter.balance()
        if json_out:
            print_json(
                {
                    "service": res.service,
                    "netuid": res.netuid,
                    "hotkey": res.hotkey,
                    "http_status": res.http_status,
                    "latency_ms": res.latency_ms,
                    "verification": res.verification,
                    "credited_usd": res.credited_usd,
                    "used_usd": res.used_usd,
                    "remaining_usd": res.remaining_usd,
                    "error": res.error,
                }
            )
            if res.error or not res.http_status or res.http_status >= 400:
                raise ServiceError(f"{res.service} balance failed: {res.error}")
            return
        if res.error or not res.http_status or res.http_status >= 400:
            raise ServiceError(
                f"{adapter.ref.display_name} (SN{adapter.netuid}) balance request failed: {res.error}",
                remediation=f"Check the manifest (`gammadesk show {adapter.netuid}`) and connectivity, then retry.",
            )
        console.print(
            kv_panel(
                f"balance — {res.service} (SN{res.netuid})",
                [
                    ("hotkey", res.hotkey),
                    ("credited_usd", res.credited_usd),
                    ("used_usd", res.used_usd),
                    ("remaining_usd", res.remaining_usd),
                    ("http", res.http_status),
                    ("latency_ms", res.latency_ms),
                    ("verification", res.verification),
                ],
            )
        )
        console.print(
            "[dim]balance is service-reported; the chain stores funding events (gamma deposits/spends), not request-level charges.[/dim]"
        )

    @app.command()
    @handle_errors
    def models(
        service: str = typer.Argument(..., help="Service name or NetUID (chutes, saygm, engy)."),
        limit: int = typer.Option(25, "--limit", help="Maximum rows to display."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """List a service's model catalog (pricing included where reported)."""
        from gammadesk.wallet import manager as wallet_manager

        cache = get_cache()
        wallet = None
        if wallet_manager.get_selection()[0]:
            try:
                wallet = selected_wallet_or_fail()
            except Exception:
                wallet = None
        recorder = LedgerRecorder()
        adapter = build_adapter(service, cache, wallet=wallet, recorder=recorder)
        rows = adapter.models()
        if json_out:
            print_json(rows)
            if not rows:
                raise ServiceError(f"{adapter.ref.display_name} returned no models")
            return
        if not rows:
            raise ServiceError(
                f"{adapter.ref.display_name} returned no models.",
                remediation=f"Check `gammadesk show {adapter.netuid}` and connectivity.",
            )
        has_prices = any("input_usd_per_mtok" in r for r in rows)
        cols = ["model"] + (["input $/Mtok", "output $/Mtok"] if has_prices else ["owner"])
        t = simple_table(f"models — {adapter.ref.display_name} (SN{adapter.netuid})", cols)
        for r in rows[:limit]:
            if has_prices:
                add_safe_row(t, r.get("id"), r.get("input_usd_per_mtok"), r.get("output_usd_per_mtok"))
            else:
                add_safe_row(t, r.get("id"), r.get("owned_by") or "-")
        console.print(t)
        if len(rows) > limit:
            console.print(f"[dim]... {len(rows) - limit} more (use --limit)[/dim]")
