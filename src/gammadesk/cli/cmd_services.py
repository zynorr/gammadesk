"""Service CLI commands: balance, models."""

from __future__ import annotations

import typer

from gammadesk.cli.common import get_cache, handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import add_safe_row, console, kv_panel, simple_table
from gammadesk.ledger.recorder import LedgerRecorder
from gammadesk.services.registry import (
    build_adapter,
    build_adapter_for_service,
    supports_balance,
)
from gammadesk.utils.errors import ServiceError, ValidationError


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
    def balances(
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Signed btauth/1 balance lookup for every service with a verified adapter."""
        cache = get_cache()
        wallet = selected_wallet_or_fail()
        recorder = LedgerRecorder()
        services = sorted(
            (s for s in cache.load_normalized() if supports_balance(s)), key=lambda s: s.netuid
        )
        if not services:
            raise ValidationError(
                "No balance-capable services in the cached catalog.",
                remediation="Run `gammadesk discover` first (network required once).",
            )

        def check(svc) -> dict:
            try:
                adapter = build_adapter_for_service(svc, wallet=wallet, recorder=recorder)
                res = adapter.balance()
                return {
                    "service": res.service,
                    "netuid": res.netuid,
                    "http_status": res.http_status,
                    "verification": res.verification,
                    "credited_usd": res.credited_usd,
                    "used_usd": res.used_usd,
                    "remaining_usd": res.remaining_usd,
                    "latency_ms": res.latency_ms,
                    "error": res.error,
                }
            except Exception as exc:  # batch isolation: one service must not hide the rest
                return {
                    "service": svc.display_name,
                    "netuid": svc.netuid,
                    "http_status": None,
                    "verification": "error",
                    "credited_usd": None,
                    "used_usd": None,
                    "remaining_usd": None,
                    "latency_ms": None,
                    "error": f"{type(exc).__name__}: {str(exc)[:120]}",
                }

        rows: list[dict] = []
        if json_out:
            for svc in services:
                rows.append(check(svc))
            print_json(rows)
            return
        with console.status("checking balances ...") as status:
            for svc in services:
                status.update(f"balance {svc.display_name} (SN{svc.netuid}) ...")
                rows.append(check(svc))

        t = simple_table(
            f"balances: signed btauth/1, {len(rows)} services (service-reported, USD)",
            ["SN", "service", "http", "verification", "credited $", "used $", "remaining $", "note"],
        )
        for r in rows:
            add_safe_row(
                t,
                r["netuid"],
                r["service"],
                r["http_status"] if r["http_status"] is not None else "-",
                r["verification"],
                r["credited_usd"] or "-",
                r["used_usd"] or "-",
                r["remaining_usd"] or "-",
                r["error"] or "",
            )
        console.print(t)
        failed = [r for r in rows if r["error"]]
        if failed:
            console.print(
                f"[yellow]{len(failed)} of {len(rows)} failed[/yellow] (see note column); "
                "run `gammadesk balance <service>` for a single strict check."
            )
        console.print(
            "[dim]balances are service-reported; the chain stores funding events "
            "(gamma deposits/spends), not request-level charges.[/dim]"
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
