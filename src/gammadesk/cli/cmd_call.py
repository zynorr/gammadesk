"""Paid service calls (gated): Desearch web search and Chutes chat.

``--dry-run`` prints the prepared request and the exact authorization scope; nothing is
signed or sent. Without it the call is attempted and refused (exit code 4) unless
~/.gammadesk/authorization.json has an ``approved_by`` field and a ``scope`` whose every
field matches: action=paid_api_call, operation, netuid, service_hotkey, hotkey,
max_cost_usd, network. The gate lives in the adapter, not in this module.
"""

from __future__ import annotations

from typing import Optional

import typer
from rich import box
from rich.markup import escape
from rich.panel import Panel

from gammadesk import config
from gammadesk.cli.common import get_cache, handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import console, esc
from gammadesk.ledger.recorder import LedgerRecorder
from gammadesk.services.registry import build_adapter
from gammadesk.utils.errors import ServiceError
from gammadesk.utils.validation import parse_positive_decimal

_NOTE = (
    "Execution is refused (exit 4) unless ~/.gammadesk/authorization.json has an approved_by "
    "field and a scope matching every field above"
)


def _panel(title: str, pairs: list[tuple[str, object]]) -> None:
    lines = []
    for key, value in pairs:
        if isinstance(value, dict):
            value = ", ".join(f"{k}={v}" for k, v in value.items())
        lines.append(f"[bold]{escape(str(key))}:[/bold] {esc(value)}")
    console.print(Panel("\n".join(lines), title=title, border_style="yellow", box=box.ROUNDED))


def _result_dict(result) -> dict:
    return {
        "service": result.service,
        "netuid": result.netuid,
        "operation": result.operation,
        "http_status": result.http_status,
        "verification": result.verification,
        "latency_ms": result.latency_ms,
        "cost_usd_reported": result.cost_usd_reported,
        "payment_status": result.payment_status,
        "error": result.error,
        "data": result.data,
    }


def _emit_result(result, json_out: bool) -> None:
    if json_out:
        if result.error:
            raise ServiceError(
                f"{result.operation} failed: {result.error}",
                remediation="Check the service manifest and your balance (`gammadesk balances`).",
            )
        print_json(_result_dict(result))
        return
    _panel(
        "Paid call result",
        [
            ("operation", result.operation),
            ("http", result.http_status),
            ("verification", result.verification),
            ("payment_status", result.payment_status),
            ("cost_usd_reported", result.cost_usd_reported),
            ("latency_ms", result.latency_ms),
            ("error", result.error),
        ],
    )
    if result.data is not None:
        console.print_json(data=result.data)
    if result.error:
        raise ServiceError(
            f"{result.operation} failed: {result.error}",
            remediation="Check the service manifest and your balance (`gammadesk balances`).",
        )


def register(app: typer.Typer) -> None:
    call_app = typer.Typer(
        help="Paid service calls (gated): dry-run previews; execution needs wallet-owner authorization.",
        no_args_is_help=True,
    )
    desearch_app = typer.Typer(no_args_is_help=True, help="Desearch (SN22) paid operations.")
    chutes_app = typer.Typer(no_args_is_help=True, help="Chutes (SN64) paid operations.")

    @desearch_app.command("web")
    @handle_errors
    def desearch_web(
        query: str = typer.Option(..., "--query", help="Search query."),
        start: Optional[int] = typer.Option(None, "--start", help="Result offset (optional)."),
        max_cost_usd: str = typer.Option(..., "--max-cost-usd", help="Owner cap for this call (USD)."),
        dry_run: bool = typer.Option(
            False, "--dry-run", help="Show the prepared request and authorization scope; nothing is signed or sent."
        ),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Paid Desearch web search (SN22). Dry run previews; execution needs owner authorization."""
        cache = get_cache()
        wallet = selected_wallet_or_fail()
        net = config.selected_network()
        cap = parse_positive_decimal(max_cost_usd, "max_cost_usd")
        recorder = None if dry_run else LedgerRecorder()
        adapter = build_adapter("desearch", cache, wallet=wallet, recorder=recorder)
        if dry_run:
            preview = adapter.prepare_web_search(query, start)
            scope = adapter.paid_call_scope("desearch.web_search", max_cost_usd=cap, network=net)
            if json_out:
                print_json({"dry_run": True, "preview": preview, "authorization_scope": scope})
                return
            _panel(
                "Paid call - dry run (not sent)",
                [
                    ("operation", "desearch.web_search"),
                    ("method", preview.get("method")),
                    ("signed path", preview.get("path")),
                    ("estimate USD/search", preview.get("cost_estimate_usd_per_search")),
                    ("max_cost_usd", str(cap)),
                    ("network", net),
                    ("requires", preview.get("requires")),
                    ("status", "NOT EXECUTED - DRY RUN"),
                    ("authorization scope", scope),
                    ("note", _NOTE),
                ],
            )
            return
        result = adapter.web_search(query, start, max_cost_usd=cap, network=net)
        _emit_result(result, json_out)

    @chutes_app.command("chat")
    @handle_errors
    def chutes_chat(
        model: str = typer.Option(..., "--model", help="Model id from `gammadesk models chutes`."),
        message: str = typer.Option(..., "--message", help="User message (sent as one user turn)."),
        max_cost_usd: str = typer.Option(..., "--max-cost-usd", help="Owner cap for this call (USD)."),
        dry_run: bool = typer.Option(
            False, "--dry-run", help="Show the prepared request and authorization scope; nothing is signed or sent."
        ),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Paid Chutes chat completion (SN64). Dry run previews; execution needs owner authorization."""
        cache = get_cache()
        wallet = selected_wallet_or_fail()
        net = config.selected_network()
        cap = parse_positive_decimal(max_cost_usd, "max_cost_usd")
        messages = [{"role": "user", "content": message}]
        recorder = None if dry_run else LedgerRecorder()
        adapter = build_adapter("chutes", cache, wallet=wallet, recorder=recorder)
        if dry_run:
            preview = adapter.prepare_chat(model, messages)
            scope = adapter.paid_call_scope(
                "chutes.chat_completions", max_cost_usd=cap, network=net
            )
            if json_out:
                print_json({"dry_run": True, "preview": preview, "authorization_scope": scope})
                return
            _panel(
                "Paid call - dry run (not sent)",
                [
                    ("operation", "chutes.chat_completions"),
                    ("method", preview.get("method")),
                    ("url", preview.get("url")),
                    ("model", preview.get("model")),
                    ("max_cost_usd", str(cap)),
                    ("network", net),
                    ("requires", preview.get("requires")),
                    ("status", "NOT EXECUTED - DRY RUN"),
                    ("authorization scope", scope),
                    ("note", _NOTE),
                ],
            )
            return
        result = adapter.chat(model, messages, max_cost_usd=cap, network=net)
        _emit_result(result, json_out)

    call_app.add_typer(desearch_app, name="desearch")
    call_app.add_typer(chutes_app, name="chutes")
    app.add_typer(call_app, name="call")
