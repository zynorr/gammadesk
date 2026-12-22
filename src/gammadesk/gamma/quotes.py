"""Mint quotes from the SDK (read-only; no transaction)."""

from __future__ import annotations

import re
from decimal import Decimal

from gammadesk.gamma.models import GammaQuote
from gammadesk.gamma.reader import read_block
from gammadesk.registry.normalizer import utc_now_iso
from gammadesk.utils.errors import ChainError
from gammadesk.utils.validation import parse_positive_decimal, validate_netuid

_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def _to_decimal(value) -> Decimal | None:
    if value is None:
        return None
    m = _NUM_RE.search(str(value))
    return Decimal(m.group(0)) if m else None


def quote_mint(sub, network: str, netuid: int, amount_tao: Decimal) -> GammaQuote:
    """Ask the chain what ``amount_tao`` would mint as gamma (no spend)."""
    validate_netuid(netuid)
    amount_tao = parse_positive_decimal(amount_tao, "amount_tao")
    try:
        q = sub.gamma.quote_mint_gamma(netuid=netuid, amount_tao=float(amount_tao))
    except Exception as exc:
        raise ChainError(
            f"quote_mint_gamma failed: {type(exc).__name__}: {str(exc)[:180]}",
            remediation="Verify the netuid exists and gamma is enabled (`gammadesk gamma balance --netuid N`).",
        ) from exc
    qd = q if isinstance(q, dict) else vars(q)
    gamma_dec = _to_decimal(qd.get("gamma"))
    if gamma_dec is None:
        raise ChainError(
            f"Could not parse gamma from quote: {qd!r}"[:200],
            remediation="The chain returned an unexpected quote shape; re-run the quote.",
        )
    return GammaQuote(
        network=network,
        netuid=netuid,
        amount_tao=str(amount_tao),
        gamma=str(gamma_dec),
        gamma_usd_estimate=str(gamma_dec),  # 1 gamma = 1 USD by design
        alpha_burned=str(qd.get("alpha_burned")) if qd.get("alpha_burned") is not None else None,
        tao_value=str(qd.get("tao_value")) if qd.get("tao_value") is not None else None,
        raw={str(k): str(v) for k, v in qd.items()},
        quoted_at=utc_now_iso(),
        block=read_block(sub),
    )
