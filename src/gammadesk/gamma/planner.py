"""Safe transaction planning (dry-run previews) for mint / spend.

Plans are produced by the official SDK (``sub.plan(intent, wallet)``) and are
NEVER submitted here. GammaDesk validates inputs and the service hotkey
against the on-chain registry snapshot before planning.
"""

from __future__ import annotations

from decimal import Decimal

from gammadesk.gamma.models import PlanPreview
from gammadesk.gamma.policy import build_policy, describe_policy
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.normalizer import utc_now_iso
from gammadesk.utils.errors import ChainError, ValidationError
from gammadesk.utils.validation import (
    parse_positive_decimal,
    validate_min_gamma_spend,
    validate_netuid,
    validate_ss58,
)

DRY_RUN_STATUS = "NOT EXECUTED - DRY RUN"


def resolve_service_for_spend(
    cache: RegistryCache, netuid: int, service_hotkey: str | None = None
) -> tuple[str, str]:
    """Return (service_hotkey, label), validated against the cached registry."""
    svc = cache.find_service(netuid)
    if svc is None:
        raise ValidationError(
            f"netuid {netuid} is not in the cached services registry.",
            remediation="Run `gammadesk discover` so the on-chain service hotkey can be verified.",
        )
    if service_hotkey is not None and service_hotkey != svc.service_hotkey:
        raise ValidationError(
            "service hotkey does not match the on-chain `services` entry for this netuid.",
            remediation=(
                f"The chain says SN{netuid} ({svc.display_name}) service hotkey is "
                f"{svc.service_hotkey}. Remove --service-hotkey or pass the exact value."
            ),
        )
    return svc.service_hotkey, svc.display_name


def _plan_to_preview(plan, *, network: str, policy_desc: dict | None) -> PlanPreview:
    args = getattr(plan, "args", {}) or {}
    return PlanPreview(
        op=str(getattr(plan, "op", "?")),
        summary=str(getattr(plan, "summary", "")),
        signer=str(getattr(plan, "signer", "")) or None,
        signer_address=str(getattr(plan, "signer_address", "")) or None,
        fee=str(getattr(plan, "fee", "?")),
        effects=[str(x) for x in (getattr(plan, "effects", []) or [])],
        warnings=[str(x) for x in (getattr(plan, "warnings", []) or [])],
        violations=[str(x) for x in (getattr(plan, "violations", []) or [])],
        ok=bool(getattr(plan, "ok", False)),
        args={str(k): str(v) for k, v in dict(args).items()},
        network=network,
        created_at=utc_now_iso(),
        dry_run=True,
        status=DRY_RUN_STATUS,
        policy=policy_desc,
    )


def plan_mint(
    network: str,
    wallet,
    hotkey_ss58: str,
    *,
    netuid: int,
    amount_tao: Decimal,
    daily_spend_cap_gamma: Decimal | None = None,
    max_spend_tao: Decimal | None = None,
) -> PlanPreview:
    """Build a MintGamma plan preview (dry run; nothing is broadcast)."""
    import bittensor as bt

    validate_netuid(netuid)
    validate_ss58(hotkey_ss58, field="hotkey")
    amount_tao = parse_positive_decimal(amount_tao, "amount_tao")
    if daily_spend_cap_gamma is not None:
        daily_spend_cap_gamma = parse_positive_decimal(
            daily_spend_cap_gamma, "daily_spend_cap_gamma"
        )
    cap = max_spend_tao if max_spend_tao is not None else amount_tao
    policy = build_policy(max_spend_tao=cap, allowed_netuids=[netuid])
    sub = bt.Subtensor(network, policy=policy)
    try:
        intent = bt.MintGamma(
            netuid=netuid,
            hotkey_ss58=hotkey_ss58,
            amount_tao=float(amount_tao),
            daily_spend_cap_gamma=(
                float(daily_spend_cap_gamma) if daily_spend_cap_gamma is not None else None
            ),
        )
        plan = sub.plan(intent, wallet)
    except Exception as exc:
        raise ChainError(
            f"plan(MintGamma) failed: {type(exc).__name__}: {str(exc)[:180]}",
            remediation="Check netuid validity, wallet availability and network connectivity.",
        ) from exc
    return _plan_to_preview(plan, network=network, policy_desc=describe_policy(policy))


def plan_spend(
    network: str,
    wallet,
    cache: RegistryCache,
    *,
    netuid: int,
    amount_gamma: Decimal,
    service_hotkey: str | None = None,
    max_spend_tao: Decimal | None = None,
) -> PlanPreview:
    """Build a SpendGamma plan preview at the registry-verified service hotkey."""
    import bittensor as bt

    validate_netuid(netuid)
    amount_gamma = validate_min_gamma_spend(
        parse_positive_decimal(amount_gamma, "amount_gamma")
    )
    hotkey, label = resolve_service_for_spend(cache, netuid, service_hotkey)
    policy = build_policy(max_spend_tao=max_spend_tao, allowed_netuids=[netuid])
    sub = bt.Subtensor(network, policy=policy)
    try:
        intent = bt.SpendGamma(
            netuid=netuid,
            service_hotkey_ss58=hotkey,
            amount_gamma=float(amount_gamma),
        )
        plan = sub.plan(intent, wallet)
    except Exception as exc:
        raise ChainError(
            f"plan(SpendGamma) failed: {type(exc).__name__}: {str(exc)[:180]}",
            remediation="Check the deposit exists (`gammadesk gamma balance --netuid N`) and retry.",
        ) from exc
    preview = _plan_to_preview(plan, network=network, policy_desc=describe_policy(policy))
    preview.args["service"] = label
    preview.args["service_hotkey"] = hotkey
    return preview
