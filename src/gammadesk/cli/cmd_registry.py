"""Registry CLI commands: discover, services, show."""

from __future__ import annotations

import typer

from gammadesk import config
from gammadesk.cli.common import cached_services_or_fail, get_cache, handle_errors, print_json
from gammadesk.cli.formatting import (
    add_safe_row,
    badge,
    console,
    heading,
    headline,
    kv_block,
    muted,
    services_table,
    simple_table,
    text_block,
    verification_counts,
)
from gammadesk.utils.errors import ValidationError


def register(app: typer.Typer) -> None:
    from gammadesk.registry.scanner import discover as discover_flow

    def _discover_cmd(
        refresh: bool = typer.Option(False, "--refresh", help="Force a live on-chain scan + manifest refresh."),
        offline: bool = typer.Option(False, "--offline", help="Use the cached snapshot only (never labelled live)."),
        no_names: bool = typer.Option(False, "--no-names", help="Skip subnet-name lookups (faster scan)."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Discover paid services from the on-chain registry and inspect manifests."""
        net = config.selected_network()
        cache = get_cache()
        with console.status("discovering ...") as status:
            result = discover_flow(
                net,
                refresh=refresh,
                offline=offline,
                include_names=not no_names,
                cache=cache,
                progress=lambda m: status.update(m),
            )
        for note in result.notes:
            muted(note)
        if json_out:
            print_json(
                {
                    "cached": result.from_cache,
                    "notes": result.notes,
                    "block": result.snapshot.block,
                    "scanned_at": result.snapshot.scanned_at,
                    "services": [s.model_dump(mode="json") for s in result.normalized],
                }
            )
            return
        console.print(services_table(result.normalized))
        counts = verification_counts(result.normalized)
        summary = "  ".join(f"{k}={v}" for k, v in sorted(counts.items()))
        muted(summary)

    app.command("discover")(_discover_cmd)

    @app.command("services")
    @handle_errors
    def services_cmd(json_out: bool = typer.Option(False, "--json", help="Machine-readable output.")) -> None:
        """Show the cached service catalog (no network)."""
        cache, services = cached_services_or_fail()
        snap = cache.load_snapshot()
        if json_out:
            print_json([s.model_dump(mode="json") for s in services])
            return
        if snap:
            muted(f"cached snapshot from {snap.scanned_at} (block {snap.block}) - NOT live")
        console.print(services_table(services))

    @app.command("show")
    @handle_errors
    def show_cmd(
        target: str = typer.Argument(..., help="NetUID (e.g. 22) or service name (e.g. desearch)."),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Show a service's identity, endpoints, payments and quick commands."""
        cache = get_cache()
        svc = cache.find_service(target)
        if svc is None:
            raise ValidationError(
                f"Service not found in cached catalog: {target!r}",
                remediation="Run `gammadesk discover` and check `gammadesk services`.",
            )
        if json_out:
            print_json(svc.model_dump(mode="json"))
            return
        def _plain(flag) -> str:
            # values are escaped by the formatter, so pass plain text (not Rich markup)
            if flag is None:
                return "?"
            return "yes" if flag else "no"

        headline(svc.display_name, f"[cyan]SN{svc.netuid}[/cyan]", badge(svc.verification))
        kv_block(
            [
                ("subnet name", svc.subnet_name),
                ("service name", svc.service_name),
                ("category", svc.category),
                ("service hotkey", svc.service_hotkey),
                ("manifest url", svc.manifest_url),
                ("publisher on-chain match", _plain(svc.publisher_onchain_match)),
                ("last checked", svc.last_checked),
            ],
            title="Identity",
        )
        kv_block(
            [
                ("gamma", _plain(svc.gamma)),
                ("btauth/1", _plain(svc.btauth)),
                ("balance url", svc.balance_url),
                ("pricing url", svc.pricing_url),
                ("docs url", svc.docs_url),
            ],
            title="Payments and authentication",
        )
        if svc.description:
            text_block("Description", svc.description)
        if svc.endpoints:
            t = simple_table(
                "Endpoints",
                ["type", "name", "endpoint", "spec/models/pricing"],
                fold=("endpoint", "spec/models/pricing"),
            )
            for e in svc.endpoints:
                extra = " ".join(x for x in [e.spec, e.models, e.pricing] if x)
                add_safe_row(t, e.type, e.name, e.endpoint, extra)
            console.print()
            console.print(t)
        if svc.payments:
            p = simple_table("Payments", ["type", "signature", "balance", "terms"], fold=("balance",))
            for x in svc.payments:
                add_safe_row(p, x.type, x.signature, x.balance, x.terms)
            console.print()
            console.print(p)
        console.print()
        heading("Next commands")
        for line in (
            f"gammadesk balance {svc.netuid}",
            f"gammadesk show {svc.netuid} --json",
            f"gammadesk models {svc.netuid}",
        ):
            console.print(f"  [cyan]{line}[/cyan]")
