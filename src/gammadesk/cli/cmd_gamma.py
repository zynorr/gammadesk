"""Gamma CLI commands (reads): balance, deposits. Plan commands in cmd_gamma_plan."""

from __future__ import annotations

from typing import Optional

import typer

from gammadesk import config
from gammadesk.cli.common import handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import console, kv_panel
from gammadesk.gamma.reader import (
    open_subtensor,
    read_balances,
    read_block,
    read_deposit,
    read_deposits,
    read_gamma_enabled,
    read_tao_usd_price,
)
from gammadesk.utils.validation import validate_netuid
from gammadesk.wallet.identity import public_identity


def register(gamma_app: typer.Typer) -> None:
    @gamma_app.command("balance")
    @handle_errors
    def gamma_balance(
        netuid: Optional[int] = typer.Option(
            None, "--netuid", help="Also show gamma_enabled + deposit for this subnet."
        ),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Read-only gamma state: oracle, balances, deposits (optionally per subnet)."""
        w = selected_wallet_or_fail()
        info = public_identity(w)
        net = config.selected_network()
        sub = open_subtensor(net)
        oracle = read_tao_usd_price(sub)
        block = read_block(sub)
        cold, hot = info["coldkey_ss58"], info["hotkey_ss58"]
        balances = read_balances(sub, cold) if cold else []
        deposits = read_deposits(sub, cold) if cold else []
        subnet = None
        if netuid is not None:
            validate_netuid(netuid)
            subnet = {
                "netuid": netuid,
                "gamma_enabled": read_gamma_enabled(sub, netuid),
                "deposit": read_deposit(sub, netuid, hot),
            }
        data = {
            "network": net,
            "block": block,
            "hotkey_ss58": hot,
            "coldkey_ss58": cold,
            "tao_usd_price": oracle,
            "gamma_balances": balances,
            "gamma_deposits": deposits,
            "subnet": subnet,
        }
        if json_out:
            print_json(data)
            return
        pairs = [
            ("network", net),
            ("block", block),
            ("hotkey ss58", hot),
            ("coldkey ss58", cold),
            ("TAO/USD accepted", oracle.get("accepted_usd") if oracle else None),
            ("coldkey gamma balances", ", ".join(balances) if balances else "none"),
            ("coldkey gamma deposits", ", ".join(deposits) if deposits else "none"),
        ]
        console.print(kv_panel("gamma state (read-only)", pairs))
        if subnet:
            console.print(
                kv_panel(
                    f"subnet {subnet['netuid']}",
                    [
                        ("gamma_enabled", subnet["gamma_enabled"]),
                        ("deposit at hotkey", subnet["deposit"]),
                    ],
                )
            )

    @gamma_app.command("deposits")
    @handle_errors
    def gamma_deposits(
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """List the coldkey's gamma deposits (all subnets)."""
        w = selected_wallet_or_fail()
        info = public_identity(w)
        sub = open_subtensor(config.selected_network())
        deposits = read_deposits(sub, info["coldkey_ss58"]) if info["coldkey_ss58"] else []
        if json_out:
            print_json({"deposits": deposits})
            return
        console.print(
            kv_panel(
                "gamma deposits",
                [
                    ("coldkey ss58", info["coldkey_ss58"]),
                    ("deposits", ", ".join(deposits) if deposits else "none"),
                ],
            )
        )
