"""Client-side execution guardrails built on ``bt.Policy``.

IMPORTANT: bt.Policy is enforced by the SDK executor on THIS machine before
signing. It is a client-side safety rail, NOT an on-chain covenant. The chain
itself still refuses invalid spends, but nothing on-chain enforces these caps
if another client signs without them.
"""

from __future__ import annotations

from decimal import Decimal

POLICY_NOTE = (
    "bt.Policy is a CLIENT-SIDE SDK guardrail enforced before signing; "
    "it is not an on-chain guarantee."
)


def build_policy(
    *,
    max_spend_tao: Decimal | None = None,
    max_fee_tao: Decimal | None = None,
    allowed_netuids: list[int] | None = None,
):
    import bittensor as bt

    kwargs: dict = {}
    if max_spend_tao is not None:
        kwargs["max_spend_tao"] = float(max_spend_tao)
    if max_fee_tao is not None:
        kwargs["max_fee_tao"] = float(max_fee_tao)
    if allowed_netuids is not None:
        kwargs["allowed_netuids"] = list(allowed_netuids)
    return bt.Policy(**kwargs)


def describe_policy(policy) -> dict:
    def g(name):
        v = getattr(policy, name, None)
        return None if v is None else str(v)

    return {
        "max_spend_tao": g("max_spend_tao"),
        "max_fee_tao": g("max_fee_tao"),
        "allowed_netuids": getattr(policy, "allowed_netuids", None),
        "allow_raw_calls": getattr(policy, "allow_raw_calls", None),
        "note": POLICY_NOTE,
    }
