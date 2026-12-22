"""Wallet CLI commands (names only; keys never leave ~/.bittensor)."""

from __future__ import annotations

import typer
from rich import box
from rich.table import Table

from gammadesk.cli.common import handle_errors, print_json
from gammadesk.cli.formatting import console, kv_panel
from gammadesk.wallet import manager as wallet_manager
from gammadesk.wallet.identity import load_wallet, public_identity


def register_wallet(wallet_app: typer.Typer) -> None:
    @wallet_app.command("list")
    @handle_errors
    def wallet_list(json_out: bool = typer.Option(False, "--json", help="Machine-readable output.")) -> None:
        """List local wallets and hotkey names (names only, never key material)."""
        listings = wallet_manager.list_wallets()
        sel_w, sel_h = wallet_manager.get_selection()
        if json_out:
            print_json(
                {
                    "wallets": [{"wallet": x.wallet, "hotkeys": x.hotkeys} for x in listings],
                    "selected": {"wallet": sel_w, "hotkey": sel_h},
                    "wallets_root": str(wallet_manager.wallets_root()),
                }
            )
            return
        if not listings:
            console.print(
                f"[yellow]No wallets found under {wallet_manager.wallets_root()}[/yellow]\n"
                "[dim]Create one with btcli (e.g. `btcli wallet create`), then rerun.[/dim]"
            )
            return
        table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan", title="local wallets (names only)")
        table.add_column("wallet")
        table.add_column("hotkeys")
        table.add_column("selected")
        for x in listings:
            mark = "[green]●[/green]" if (x.wallet == sel_w and sel_h in x.hotkeys) else ""
            table.add_row(x.wallet, ", ".join(x.hotkeys) or "-", mark)
        console.print(table)

    @wallet_app.command("select")
    @handle_errors
    def wallet_select(
        wallet: str = typer.Argument(..., help="Wallet (coldkey) name."),
        hotkey: str = typer.Option(..., "--hotkey", "-H", help="Hotkey name used for signing."),
    ) -> None:
        """Select the wallet/hotkey GammaDesk uses for signed requests and planning."""
        wallet_manager.set_selection(wallet, hotkey)
        w = load_wallet(wallet, hotkey)
        info = public_identity(w)
        console.print(
            kv_panel(
                "wallet selected",
                [
                    ("wallet", info["wallet"]),
                    ("hotkey", info["hotkey"]),
                    ("hotkey ss58", info["hotkey_ss58"]),
                    ("coldkey ss58", info["coldkey_ss58"]),
                ],
            )
        )
