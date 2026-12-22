"""Core CLI commands: doctor, network."""

from __future__ import annotations

import sys

import typer
from rich.table import Table

from gammadesk import PINNED_SDK_VERSION, config
from gammadesk.cli.common import handle_errors
from gammadesk.cli.formatting import console, esc, heading, kv_block
from gammadesk.utils.errors import NetworkError
from gammadesk.wallet import manager as wallet_manager
from gammadesk.wallet.safety import financial_execution_enabled


def register(app: typer.Typer) -> None:
    @app.command()
    @handle_errors
    def doctor(offline: bool = typer.Option(False, "--offline", help="Skip network checks.")) -> None:
        """Check environment, SDK pin, state dirs, wallet and network."""
        results: list[tuple[str, str, bool, str]] = []

        py_ok = sys.version_info >= (3, 11)
        results.append(("Environment", "python >= 3.11", py_ok, sys.version.split()[0]))

        sdk_ok = False
        sdk_detail = "not importable"
        try:
            import bittensor as bt

            sdk_ok = True
            sdk_detail = bt.__version__
        except Exception as exc:
            sdk_detail = type(exc).__name__
        results.append(("SDK", "bittensor SDK import", sdk_ok, sdk_detail))
        results.append(
            ("SDK", f"SDK pinned == {PINNED_SDK_VERSION}", sdk_detail == PINNED_SDK_VERSION, sdk_detail)
        )

        home_ok = False
        detail = ""
        try:
            probe = config.home_dir() / ".write_test"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            home_ok = True
        except Exception as exc:
            detail = str(exc)[:60]
        results.append(
            ("Environment", "GAMMADESK_HOME writable", home_ok, detail or str(config.home_dir()))
        )

        wallets = wallet_manager.list_wallets()
        sel_w, sel_h = wallet_manager.get_selection()
        wdetail = f"{len(wallets)} wallet(s)"
        wdetail += f"; selected: {sel_w}/{sel_h}" if sel_w else "; none selected"
        results.append(("Wallet", "wallets discovered", True, wdetail))

        auth_enabled = financial_execution_enabled()
        results.append(
            (
                "Wallet",
                "financial execution disabled by design",
                not auth_enabled,
                "authorization file PRESENT" if auth_enabled else "no authorization.json (expected)",
            )
        )

        if offline:
            results.append(("Network", "network reachable", True, "skipped (--offline)"))
        else:
            net_ok = False
            net_detail = ""
            try:
                import bittensor as bt

                sub = bt.Subtensor(config.selected_network())
                net_detail = f"{config.selected_network()} block {sub.block}"
                net_ok = True
            except Exception as exc:
                net_detail = f"{type(exc).__name__}: {str(exc)[:60]}"
            results.append(("Network", "network reachable", net_ok, net_detail))

        console.print("[bold]gammadesk doctor[/bold]")
        groups: list[str] = []
        for group, _name, _ok, _det in results:
            if group not in groups:
                groups.append(group)
        narrow = console.width < 70
        for group in groups:
            console.print()
            heading(group)
            if narrow:
                for row_group, name, ok, det in results:
                    if row_group != group:
                        continue
                    status = "[green]OK[/green]" if ok else "[red]FAIL[/red]"
                    console.print(f"{esc(name)}  {status}")
                    if det:
                        console.print(f"  [dim]{esc(det)}[/dim]")
                continue
            grid = Table.grid(padding=(0, 2))
            grid.add_column(no_wrap=True)
            grid.add_column(no_wrap=True)
            grid.add_column(style="dim", overflow="fold")
            for row_group, name, ok, det in results:
                if row_group == group:
                    grid.add_row(esc(name), "[green]OK[/green]" if ok else "[red]FAIL[/red]", esc(det))
            console.print(grid)

        critical_names = {"python >= 3.11", "bittensor SDK import", "GAMMADESK_HOME writable"}
        if not offline:
            critical_names.add("network reachable")
        if any(not ok for _, name, ok, _ in results if name in critical_names):
            raise typer.Exit(code=1)

    @app.command()
    @handle_errors
    def network() -> None:
        """Show network, block, TAO/USD oracle and cached registry metadata."""
        from gammadesk.gamma.reader import open_subtensor, read_block, read_tao_usd_price
        from gammadesk.registry.cache import RegistryCache

        net = config.selected_network()
        try:
            sub = open_subtensor(net)
            block = read_block(sub)
            oracle = read_tao_usd_price(sub)
        except Exception as exc:
            raise NetworkError(
                f"Could not reach the Bittensor network ({net}): {type(exc).__name__}",
                remediation="Check connectivity or set BT_NETWORK. Use --offline commands with a cached snapshot.",
            ) from exc

        pairs = [("network", net), ("block", block)]
        if oracle:
            pairs += [
                ("TAO/USD accepted", oracle.get("accepted_usd")),
                ("TAO/USD feed", oracle.get("feed_usd")),
                ("fed_at block", oracle.get("fed_at")),
            ]
        snap = RegistryCache(config.cache_dir()).load_snapshot()
        if snap:
            pairs += [
                ("cached snapshot", f"{snap.scanned_at} at block {snap.block}"),
                ("cached services", len(snap.services)),
                ("cached subnets", snap.subnet_count),
            ]
        else:
            pairs.append(("cached snapshot", "none - run `gammadesk discover`"))
        kv_block(pairs, title="Network")
