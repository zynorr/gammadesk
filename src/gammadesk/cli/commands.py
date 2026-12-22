"""Assemble the GammaDesk Typer application."""

from __future__ import annotations

import typer

from gammadesk import PINNED_SDK_VERSION, __version__
from gammadesk.cli.formatting import console


def _print_version(value: bool) -> None:
    if value:
        console.print(f"gammadesk {__version__} (bittensor pin {PINNED_SDK_VERSION})")
        raise typer.Exit()


def build_app() -> typer.Typer:
    app = typer.Typer(
        name="gammadesk",
        help="One hotkey for every paid Bittensor service: discover, fund, authenticate, call and audit subnet services.",
        no_args_is_help=True,
        add_completion=False,
        rich_markup_mode="rich",
    )

    @app.callback()
    def _root(
        version: bool = typer.Option(
            None,
            "--version",
            is_eager=True,
            callback=_print_version,
            help="Show version and exit.",
        ),
    ) -> None:
        """GammaDesk — wallet-native client for Bittensor's paid subnet services."""

    from gammadesk.cli import (
        cmd_call,
        cmd_core,
        cmd_gamma,
        cmd_gamma_extra,
        cmd_gamma_tx,
        cmd_ledger,
        cmd_registry,
        cmd_services,
        cmd_wallet,
    )

    cmd_core.register(app)
    cmd_registry.register(app)
    cmd_services.register(app)
    cmd_call.register(app)

    wallet_app = typer.Typer(
        help="Wallet discovery/selection (names only; keys never leave ~/.bittensor).",
        no_args_is_help=True,
    )
    cmd_wallet.register_wallet(wallet_app)
    app.add_typer(wallet_app, name="wallet")

    gamma_app = typer.Typer(
        help="Gamma: read state, quote mints, plan transactions (dry runs only; broadcasting disabled).",
        no_args_is_help=True,
    )
    cmd_gamma.register(gamma_app)
    cmd_gamma_extra.register(gamma_app)
    cmd_gamma_tx.register(gamma_app)
    app.add_typer(gamma_app, name="gamma")

    console_app = typer.Typer(
        help="Static read-only console export (cached registry + ledger; no wallet in browser).",
        no_args_is_help=True,
    )
    cmd_ledger.register_console(console_app)
    app.add_typer(console_app, name="console")

    cmd_ledger.register(app)
    return app


app = build_app()
