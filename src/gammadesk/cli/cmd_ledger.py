"""Ledger CLI commands + console export."""

from __future__ import annotations

from typing import Optional

import typer

from gammadesk.cli.common import handle_errors, print_json
from gammadesk.cli.formatting import (
    add_safe_row,
    console,
    esc,
    kv_block,
    muted,
    simple_table,
    verification_short,
)
from gammadesk.ledger.database import LedgerDB
from gammadesk.ledger.export import export_json, export_requests_csv
from gammadesk.ledger.reconciliation import reconcile
from gammadesk.utils.errors import ValidationError


def register(app: typer.Typer) -> None:
    @app.command("ledger")
    @handle_errors
    def ledger_cmd(
        service: Optional[str] = typer.Option(None, "--service", help="Filter by service."),
        limit: int = typer.Option(25, "--limit", help="Rows to display."),
        export: Optional[str] = typer.Option(None, "--export", help="csv | json"),
        out: Optional[str] = typer.Option(None, "--out", help="Export path (default ledger_export.<fmt>)."),
        reconcile_flag: bool = typer.Option(False, "--reconcile", help="Run reconciliation and print report."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Show the local receipt ledger (requests, costs, verification levels)."""
        db = LedgerDB()
        try:
            if export:
                fmt = export.lower()
                if fmt not in ("csv", "json"):
                    raise ValidationError("--export must be 'csv' or 'json'")
                target = out or f"ledger_export.{fmt}"
                p = export_requests_csv(db, target) if fmt == "csv" else export_json(db, target)
                console.print(f"[green]exported[/green] {fmt} -> {p}")
                return
            if reconcile_flag:
                report = reconcile(db)
                if json_out:
                    print_json(report)
                else:
                    kv_block(
                        [
                            ("services", len(report["services"])),
                            ("warnings", len(report["warnings"])),
                            ("chain funding events", report["chain_funding_events"]),
                        ],
                        title="Reconciliation",
                    )
                    for w in report["warnings"]:
                        console.print(
                            "[yellow]warning[/yellow] "
                            + esc(f"{w['service']}: {w['issue']} - {w['detail']}")
                        )
                    for n in report["notes"]:
                        muted(f"note: {n}")
                return
            rows = db.requests(service=service, limit=limit)
            if json_out:
                print_json(rows)
                return
            if not rows:
                muted("Ledger is empty. Run `gammadesk balance desearch` to record a signed call.")
                return
            if console.width < 70:
                for r in rows:
                    when = (r["ts_utc"] or "")[5:19].replace("T", " ")
                    status = r["http_status"] if r["http_status"] is not None else "-"
                    console.print(
                        esc(
                            f"{when}  {r['service']}  {r['operation']}  "
                            f"http {status}  {verification_short(r['verification'])}"
                        )
                    )
            else:
                narrow = console.width < 95
                columns = ["time", "service", "op", "http"]
                if not narrow:
                    columns.append("ms")
                columns += ["cost $", "payment", "verification"]
                t = simple_table(
                    f"Ledger - last {len(rows)} receipts (local; costs service-reported)",
                    columns,
                    fold=("service",),
                )
                for r in rows:
                    cells = [
                        (r["ts_utc"] or "")[5:19].replace("T", " "),
                        r["service"],
                        r["operation"],
                        r["http_status"] if r["http_status"] is not None else "-",
                    ]
                    if not narrow:
                        cells.append(r["latency_ms"] if r["latency_ms"] is not None else "-")
                    cells += [
                        r["cost_usd_reported"] or "-",
                        r["payment_status"],
                        verification_short(r["verification"]),
                    ]
                    add_safe_row(t, *cells)
                console.print(t)
            muted(
                "Local receipts only, not per-request on-chain records; "
                "chain gamma_spent is an aggregate counter."
            )
        finally:
            db.close()


def register_console(console_app: typer.Typer) -> None:
    @console_app.command("export")
    @handle_errors
    def console_export(
        out: str = typer.Option("web/console", "--out", help="Directory for data.js (static console assets live there)."),
    ) -> None:
        """Write data.js (cached registry + ledger export) for the static console."""
        from gammadesk.cli.console_export import export_console_data

        p = export_console_data(out)
        console.print(f"[green]console data written[/green] -> {p}")
        console.print(f"[dim]serve with: python -m http.server 8787 --directory {out}[/dim]")
