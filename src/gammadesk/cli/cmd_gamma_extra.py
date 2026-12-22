"""Gamma CLI commands: spent (aggregate) and quote (read-only)."""

from __future__ import annotations

from typing import Optional

import typer

from gammadesk import config
from gammadesk.cli.common import get_cache, handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import console, kv_panel
from gammadesk.gamma.quotes import quote_mint
from gammadesk.gamma.reader import open_subtensor, read_spent
from gammadesk.utils.errors import ValidationError
from gammadesk.utils.validation import parse_positive_decimal, validate_netuid
from gammadesk.wallet.identity import public_identity


def register(gamma_app: typer.Typer) -> None:
    @gamma_app.command("spent")
    @handle_errors
    def gamma_spent(
        netuid: int = typer.Option(..., "--netuid", help="Service subnet."),
        service_hotkey: Optional[str] = typer.Option(None, "--service-hotkey", help="Exact service hotkey override."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Aggregate gamma your hotkey has spent at a service (chain counter)."""
        validate_netuid(netuid)
        cache = get_cache()
        svc = cache.find_service(netuid)
        if svc is None:
            raise ValidationError(
                f"netuid {netuid} not in cached registry", remediation="Run `gammadesk discover` first."
            )
        hotkey_ = service_hotkey or svc.service_hotkey
        if service_hotkey and service_hotkey != svc.service_hotkey:
            raise ValidationError("service hotkey does not match the on-chain services entry for this netuid.")
        w = selected_wallet_or_fail()
        info = public_identity(w)
        sub = open_subtensor(config.selected_network())
        val = read_spent(sub, netuid, hotkey_, info["hotkey_ss58"])
        if json_out:
            print_json(
                {"netuid": netuid, "service_hotkey": hotkey_, "hotkey": info["hotkey_ss58"], "gamma_spent": val}
            )
            return
        console.print(
            kv_panel(
                "gamma spent (aggregate counter — NOT per request)",
                [
                    ("netuid", netuid),
                    ("service", svc.display_name),
                    ("service hotkey", hotkey_),
                    ("hotkey", info["hotkey_ss58"]),
                    ("gamma_spent", val),
                ],
            )
        )

    @gamma_app.command("quote")
    @handle_errors
    def gamma_quote(
        netuid: int = typer.Option(..., "--netuid", help="Subnet to mint on."),
        amount_tao: str = typer.Option(..., "--amount-tao", help="TAO to spend on the mint (e.g. 0.01)."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Quote a gamma mint (read-only; nothing is spent)."""
        validate_netuid(netuid)
        amount = parse_positive_decimal(amount_tao, "amount_tao")
        sub = open_subtensor(config.selected_network())
        q = quote_mint(sub, config.selected_network(), netuid, amount)
        if json_out:
            print_json(q.model_dump(mode="json"))
            return
        console.print(
            kv_panel(
                "gamma mint quote (read-only)",
                [
                    ("network", q.network),
                    ("netuid", q.netuid),
                    ("amount_tao", q.amount_tao),
                    ("expected gamma", q.gamma),
                    ("gamma USD value", q.gamma_usd_estimate),
                    ("alpha burned", q.alpha_burned),
                    ("tao value", q.tao_value),
                    ("quoted_at", q.quoted_at),
                    ("block", q.block),
                ],
            )
        )
        console.print("[dim]quote only — no transaction was created or broadcast[/dim]")
