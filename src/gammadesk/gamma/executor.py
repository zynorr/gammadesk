"""Guarded transaction execution.

DELIBERATELY DISABLED in this build. Execution only proceeds when a separate
wallet-owner authorization file exists at ~/.gammadesk/authorization.json and
its ``scope`` exactly matches the requested operation. The CLI never creates
that file; see docs/gamma-payments.md.

The execution connection is opened with the same client-side ``bt.Policy`` the
plan preview was produced under, so the SDK re-checks the spend cap and allowed
NetUIDs before signing. That policy is a local guardrail, not an on-chain limit.
"""

from __future__ import annotations

from decimal import Decimal

from gammadesk.gamma.policy import build_policy
from gammadesk.wallet.safety import require_financial_authorization


def _execute(network: str, wallet, intent, *, policy) -> dict:
    """Low-level executor; only reachable after the authorization gate passes."""
    import bittensor as bt

    sub = bt.Subtensor(network, policy=policy)
    result = sub.execute(intent, wallet)
    ok = bool(getattr(result, "success", False))
    err = getattr(result, "error", None)
    return {
        "success": ok,
        "block_hash": str(getattr(result, "block_hash", "")) or None,
        "extrinsic_id": str(getattr(result, "extrinsic_id", "")) or None,
        "error_code": str(getattr(err, "code", "")) if err else None,
        "remediation": str(getattr(err, "remediation", "")) if err else None,
    }


def execute_mint(
    network: str,
    wallet,
    *,
    netuid: int,
    hotkey_ss58: str,
    amount_tao: Decimal,
    daily_spend_cap_gamma: Decimal | None,
) -> dict:
    scope = {
        "action": "mint_gamma",
        "netuid": netuid,
        "hotkey": hotkey_ss58,
        "amount_tao": str(amount_tao),
        "daily_spend_cap_gamma": str(daily_spend_cap_gamma)
        if daily_spend_cap_gamma is not None
        else None,
        "network": network,
    }
    require_financial_authorization(scope)  # raises unless exact match
    import bittensor as bt

    # Same cap the plan was previewed under (planner default: cap = amount_tao).
    policy = build_policy(max_spend_tao=amount_tao, allowed_netuids=[netuid])
    intent = bt.MintGamma(
        netuid=netuid,
        hotkey_ss58=hotkey_ss58,
        amount_tao=float(amount_tao),
        daily_spend_cap_gamma=(
            float(daily_spend_cap_gamma) if daily_spend_cap_gamma is not None else None
        ),
    )
    return _execute(network, wallet, intent, policy=policy)


def execute_spend(
    network: str,
    wallet,
    *,
    netuid: int,
    service_hotkey_ss58: str,
    amount_gamma: Decimal,
) -> dict:
    scope = {
        "action": "spend_gamma",
        "netuid": netuid,
        "service_hotkey": service_hotkey_ss58,
        "amount_gamma": str(amount_gamma),
        "network": network,
    }
    require_financial_authorization(scope)
    import bittensor as bt

    policy = build_policy(allowed_netuids=[netuid])
    intent = bt.SpendGamma(
        netuid=netuid,
        service_hotkey_ss58=service_hotkey_ss58,
        amount_gamma=float(amount_gamma),
    )
    return _execute(network, wallet, intent, policy=policy)
