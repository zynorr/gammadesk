"""Gamma CLI commands (transactions): mint/spend planning with dry-run default.

Broadcasting is DISABLED in this build. Without --dry-run, the guarded
executor is invoked and refuses unless a wallet-owner authorization file at
~/.gammadesk/authorization.json matches the exact operation scope.
"""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Optional

import typer

from gammadesk import config
from gammadesk.cli.common import get_cache, handle_errors, print_json, selected_wallet_or_fail
from gammadesk.cli.formatting import console, plan_panel
from gammadesk.gamma.planner import plan_mint, plan_spend
from gammadesk.utils.errors import ValidationError
from gammadesk.utils.validation import parse_positive_decimal
from gammadesk.wallet.identity import public_identity

POLICY_KV = "[dim]bt.Policy is a client-side SDK guardrail enforced before signing; it is not an on-chain guarantee.[/dim]"
_DRY_RUN_HELP = (
    "Show the plan only. Without this flag execution is attempted and refused "
    "unless a wallet-owner authorization file matches the exact scope."
)


def _decimal_opt(value: str | None, field: str) -> Decimal | None:
    if value is None:
        return None
    return parse_positive_decimal(value, field)


def register(gamma_app: typer.Typer) -> None:
    @gamma_app.command("mint")
    @handle_errors
    def gamma_mint(
        netuid: int = typer.Option(..., "--netuid", help="Subnet to mint gamma on."),
        amount_tao: str = typer.Option(..., "--amount-tao", help="TAO to spend (e.g. 0.01)."),
        daily_cap_gamma: Optional[str] = typer.Option(None, "--daily-cap-gamma", help="Deposit daily spend cap (gamma)."),
        max_spend_tao: Optional[str] = typer.Option(None, "--max-spend-tao", help="Client-side Policy cap (TAO)."),
        dry_run: bool = typer.Option(False, "--dry-run", help=_DRY_RUN_HELP),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Plan a gamma mint (dry run). Broadcasting is disabled in this build."""
        w = selected_wallet_or_fail()
        info = public_identity(w)
        net = config.selected_network()
        amount = parse_positive_decimal(amount_tao, "amount_tao")
        cap_gamma = _decimal_opt(daily_cap_gamma, "daily_spend_cap_gamma")
        preview = plan_mint(
            net,
            w,
            info["hotkey_ss58"],
            netuid=netuid,
            amount_tao=amount,
            daily_spend_cap_gamma=cap_gamma,
            max_spend_tao=_decimal_opt(max_spend_tao, "max_spend_tao"),
        )
        def _run_mint() -> dict:
            from gammadesk.gamma.executor import execute_mint

            return execute_mint(
                net,
                w,
                netuid=netuid,
                hotkey_ss58=info["hotkey_ss58"],
                amount_tao=amount,
                daily_spend_cap_gamma=cap_gamma,
            )

        if json_out:
            if dry_run:
                print_json(preview.model_dump(mode="json"))
                return
            print_json({"plan": preview.model_dump(mode="json"), "execution": _run_mint()})
            return
        console.print(plan_panel(preview))
        console.print(POLICY_KV)
        if not dry_run:
            console.print(json.dumps(_run_mint(), indent=1))

    @gamma_app.command("spend")
    @handle_errors
    def gamma_spend(
        netuid: int = typer.Option(..., "--netuid", help="Service subnet."),
        amount_gamma: str = typer.Option(..., "--amount-gamma", help="Gamma to spend (min 0.1)."),
        service: Optional[str] = typer.Option(None, "--service", help="Service name from the cached registry."),
        service_hotkey: Optional[str] = typer.Option(None, "--service-hotkey", help="Exact service hotkey."),
        max_spend_tao: Optional[str] = typer.Option(None, "--max-spend-tao", help="Client-side Policy cap (TAO)."),
        dry_run: bool = typer.Option(False, "--dry-run", help=_DRY_RUN_HELP),
        json_out: bool = typer.Option(False, "--json", help="Machine-readable output."),
    ) -> None:
        """Plan a gamma spend at a registry-verified service hotkey (dry run)."""
        cache = get_cache()
        resolved_hotkey = service_hotkey
        if service:
            svc = cache.find_service(service)
            if svc is None:
                raise ValidationError(f"Unknown service: {service!r}", remediation="Run `gammadesk discover`.")
            if svc.netuid != netuid:
                raise ValidationError(
                    f"service {svc.display_name} is SN{svc.netuid}, not SN{netuid}",
                    remediation="Pass the matching --netuid for the service.",
                )
            resolved_hotkey = svc.service_hotkey
        w = selected_wallet_or_fail()
        net = config.selected_network()
        amount = parse_positive_decimal(amount_gamma, "amount_gamma")
        preview = plan_spend(
            net,
            w,
            cache,
            netuid=netuid,
            amount_gamma=amount,
            service_hotkey=resolved_hotkey,
            max_spend_tao=_decimal_opt(max_spend_tao, "max_spend_tao"),
        )
        def _run_spend() -> dict:
            from gammadesk.gamma.executor import execute_spend

            hot = preview.args.get("service_hotkey") or resolved_hotkey
            return execute_spend(
                net,
                w,
                netuid=netuid,
                service_hotkey_ss58=hot,
                amount_gamma=amount,
            )

        if json_out:
            if dry_run:
                print_json(preview.model_dump(mode="json"))
                return
            print_json({"plan": preview.model_dump(mode="json"), "execution": _run_spend()})
            return
        console.print(plan_panel(preview))
        console.print(POLICY_KV)
        if not dry_run:
            console.print(json.dumps(_run_spend(), indent=1))
