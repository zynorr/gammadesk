"""Financial authorization gate.

GammaDesk ships with financial execution DISABLED. A real mint/spend can only
be broadcast when a separate wallet-owner authorization file exists at
~/.gammadesk/authorization.json and its ``scope`` matches the exact operation
being attempted (action, netuid, hotkey, amounts, cap). The CLI never creates
this file. See docs/gamma-payments.md for the runbook.

This is deliberately strict: a CLI flag or config setting alone is NOT
sufficient authorization.
"""

from __future__ import annotations

import json

from gammadesk import config
from gammadesk.utils.errors import FinancialAuthorizationRequired

_RUNBOOK = "docs/gamma-payments.md (Funded micro-payment runbook)"


def load_authorization() -> dict | None:
    p = config.authorization_path()
    if not p.exists():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def financial_execution_enabled() -> bool:
    auth = load_authorization()
    return bool(auth and isinstance(auth.get("scope"), dict) and auth.get("approved_by"))


def require_financial_authorization(
    scope: dict, *, no_effect: str = "No transaction was broadcast."
) -> dict:
    """Return the authorization record if it matches ``scope`` exactly.

    Every key/value in the requested scope must be present and equal in the
    authorization file's ``scope``. Contains no numeric tolerance. ``no_effect``
    completes the refusal message (mint/spend say broadcast, paid calls say sent).
    """
    unauthorized = FinancialAuthorizationRequired(
        f"Financial execution is disabled in this build. {no_effect}",
        remediation=(
            "A wallet owner must review the dry-run plan and create ~/.gammadesk/authorization.json "
            f"with an exact matching scope before any mint/spend or paid call can execute. See {_RUNBOOK}."
        ),
    )
    auth = load_authorization()
    if not auth or not isinstance(auth.get("scope"), dict):
        raise unauthorized
    approved = auth["scope"]
    for k, v in scope.items():
        if str(approved.get(k)) != str(v):
            raise FinancialAuthorizationRequired(
                f"Authorization scope mismatch on '{k}': approved={approved.get(k)!r} attempted={v!r}. {no_effect}",
                remediation=f"Re-run the dry-run, review the plan, then update the authorization scope. See {_RUNBOOK}.",
            )
    return auth
