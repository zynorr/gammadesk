"""Abstract subnet service adapter with signed HTTP + ledger recording.

Every request is recorded in the local ledger with an explicit verification
level. Paid operations are gated: this build never sends paid requests.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any
from urllib.parse import urlparse

import httpx

from gammadesk.ledger.recorder import LedgerRecorder
from gammadesk.net import PinnedIPTransport
from gammadesk.registry.models import NormalizedService
from gammadesk.registry.security import USER_AGENT, url_safety_issues
from gammadesk.utils.errors import (
    FinancialAuthorizationRequired,
    NetworkError,
    NotSupportedError,
    SecurityViolation,
    ValidationError,
)
from gammadesk.utils.logging import logger
from gammadesk.wallet.signer import signed_headers


def ensure_safe_service_url(url: str, *, purpose: str = "service endpoint") -> str:
    """Validate a manifest-declared URL before attaching signed headers to it.

    Manifests are untrusted input. Without this check a malicious manifest could
    point balance_url (or any endpoint) at localhost / a private address and
    collect btauth/1-signed requests (SSRF). Same policy as the registry
    fetcher: HTTPS only; DNS resolution must yield public IPs; no userinfo.
    """
    issues = url_safety_issues(url)
    if issues:
        if all(i.startswith("dns_fail") for i in issues):
            raise NetworkError(
                f"DNS resolution failed for {purpose} URL ({url[:100]!r}): {issues[0]}",
                remediation="Transient resolver failure; retry shortly.",
            )
        raise SecurityViolation(
            f"Refusing to call unsafe {purpose} URL ({url[:100]!r}): {', '.join(issues[:3])}",
            remediation=(
                "The service manifest declares a non-HTTPS or private destination. "
                "GammaDesk will not send signed requests there. Report the manifest to the subnet; "
                "use `gammadesk show <netuid>` to inspect its declared endpoints."
            ),
        )
    return url



def paid_operation_blocked(operation: str) -> FinancialAuthorizationRequired:
    return FinancialAuthorizationRequired(
        f"Paid operation '{operation}' is disabled in this build. No paid request was sent.",
        remediation=(
            "The funded gateway is pending explicit wallet-owner authorization. "
            "Run `gammadesk gamma quote` / `--dry-run` plans and see docs/gamma-payments.md."
        ),
    )


def openai_model_rows(data: Any) -> list[dict]:
    """Rows from an OpenAI-style {"data": [...]} payload; empty for any other shape."""
    if not isinstance(data, dict):
        return []
    rows = data.get("data")
    if not isinstance(rows, list):
        return []
    return [row for row in rows if isinstance(row, dict)]


@dataclass
class PaidCallResult:
    service: str
    netuid: int
    operation: str
    http_status: int | None = None
    verification: str = "http_observation"
    latency_ms: int | None = None
    cost_usd_reported: str | None = None
    payment_status: str = "unknown"
    data: Any = None
    error: str | None = None


@dataclass
class BalanceResult:
    service: str
    netuid: int
    hotkey: str | None = None
    http_status: int | None = None
    credited_usd: str | None = None
    used_usd: str | None = None
    remaining_usd: str | None = None
    raw: dict = field(default_factory=dict)
    latency_ms: int | None = None
    verification: str = "http_observation"
    error: str | None = None


class BaseServiceAdapter:
    """Common interface. Service-specific behaviour stays in subclasses."""

    name: str = "base"
    #: whether the balance endpoint expects ?hotkey=<ss58> (signed with path+query)
    balance_uses_hotkey_query: bool = False
    #: fallback balance URL if the manifest did not declare one
    fallback_balance_url: str | None = None

    def __init__(
        self, ref: NormalizedService, *, wallet=None, recorder: LedgerRecorder | None = None
    ) -> None:
        self.ref = ref
        self.wallet = wallet
        self.recorder = recorder

    # --- identity helpers ------------------------------------------------------
    @property
    def netuid(self) -> int:
        return self.ref.netuid

    @property
    def service_hotkey(self) -> str:
        return self.ref.service_hotkey

    def user_hotkey(self) -> str | None:
        if self.wallet is None:
            return None
        try:
            return self.wallet.hotkey.ss58_address
        except Exception:
            return None

    def _require_wallet(self):
        if self.wallet is None:
            raise ValidationError(
                "A wallet is required for signed requests.",
                remediation="Run `gammadesk wallet list` and `gammadesk wallet select <wallet> --hotkey <hotkey>`.",
            )
        return self.wallet

    def _client(self) -> httpx.Client:
        return httpx.Client(
            timeout=httpx.Timeout(20.0),
            follow_redirects=False,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"},
            # Connection-level pinning: connect only to the validated IP while
            # keeping the service hostname as TLS SNI/cert name and Host header.
            transport=PinnedIPTransport(limits=httpx.Limits(max_keepalive_connections=0)),
        )

    def _build_target(self, url: str, include_hotkey_query: bool) -> str:
        u = urlparse(url)
        path = u.path or "/"
        if include_hotkey_query:
            hot = self.user_hotkey()
            if hot:
                path += ("&" if u.query else "?") + f"hotkey={hot}"
        return path

    def _http_get(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        method: str = "GET",
        body: bytes = b"",
    ) -> tuple[int | None, Any, int | None, str | None]:
        """HTTP request; return (status, parsed body, latency_ms, transport error).

        JSON is preferred; a non-JSON body is wrapped as {"text": ...} so callers can
        report it without raising.
        """
        t0 = time.time()
        status: int | None = None
        data: Any = None
        err: str | None = None
        try:
            with self._client() as client:
                r = client.request(
                    method, url, headers=headers, content=body if body else None
                )
                status = r.status_code
                try:
                    data = r.json()
                except Exception:
                    data = {"text": r.text[:400]}
        except httpx.HTTPError as exc:
            err = f"{type(exc).__name__}: {str(exc)[:120]}"
        latency_ms = int((time.time() - t0) * 1000)
        if status is None:
            data = {"error": err or "request_failed"}
        return status, data, latency_ms, err

    def _record_call(
        self,
        *,
        operation: str,
        http_status: int | None,
        latency_ms: int | None,
        verification: str,
        notes: str | None,
        cost_usd_reported: str | None = None,
        cost_source: str | None = None,
        payment_status: str = "not_charged",
    ) -> None:
        if self.recorder is None:
            return
        try:
            self.recorder.record_http_call(
                service=self.ref.display_name,
                netuid=self.netuid,
                service_hotkey=self.service_hotkey,
                user_hotkey=self.user_hotkey(),
                operation=operation,
                http_status=http_status,
                latency_ms=latency_ms,
                cost_usd_reported=cost_usd_reported,
                cost_source=cost_source
                or ("none_readonly" if (http_status or 0) < 400 else "none_error"),
                payment_status=payment_status,
                verification=verification,
                notes=notes,
            )
        except Exception as exc:
            logger.debug("ledger record failed: %s", exc)

    def _signed_get(
        self, url: str, *, include_hotkey_query: bool, operation: str
    ) -> tuple[int | None, Any, int | None]:
        """Signed btauth/1 GET; signs the exact path (and query) sent on the wire."""
        ensure_safe_service_url(url)
        wallet = self._require_wallet()
        path = self._build_target(url, include_hotkey_query)
        headers = signed_headers(
            wallet, method="GET", path=path, body=b"", receiver_ss58=self.service_hotkey
        )
        u = urlparse(url)
        full_url = f"{u.scheme}://{u.netloc}{path}"
        status, data, latency_ms, err = self._http_get(full_url, headers=headers)

        verification = "http_observation"
        notes = err
        if status == 401:
            notes = notes or "auth_rejected"
        elif status == 402:
            notes = notes or "insufficient_balance"
        if isinstance(data, dict) and status and 200 <= status < 300:
            user = self.user_hotkey()
            if user and data.get("hotkey") == user:
                verification = "signed_hotkey_echo"

        self._record_call(
            operation=operation,
            http_status=status,
            latency_ms=latency_ms,
            verification=verification,
            notes=notes,
        )
        return status, data, latency_ms

    def _signed_request(
        self, method: str, url: str, *, body: bytes = b""
    ) -> tuple[int | None, Any, int | None, str | None]:
        """Signed btauth/1 request (GET, or POST with body); signs the exact request sent."""
        ensure_safe_service_url(url)
        wallet = self._require_wallet()
        u = urlparse(url)
        path = (u.path or "/") + (f"?{u.query}" if u.query else "")
        headers = signed_headers(
            wallet, method=method, path=path, body=body, receiver_ss58=self.service_hotkey
        )
        if body:
            headers = {**headers, "Content-Type": "application/json"}
        full_url = f"{u.scheme}://{u.netloc}{path}"
        return self._http_get(full_url, headers=headers, method=method, body=body)

    def paid_call_scope(self, operation: str, *, max_cost_usd: Decimal, network: str) -> dict:
        """Scope a wallet-owner authorization file must match before a paid call runs."""
        user = self.user_hotkey()
        if user is None:
            raise ValidationError(
                "A wallet is required for paid calls.",
                remediation="Run `gammadesk wallet list` and `gammadesk wallet select <wallet> --hotkey <hotkey>`.",
            )
        return {
            "action": "paid_api_call",
            "operation": operation,
            "netuid": self.netuid,
            "service_hotkey": self.service_hotkey,
            "hotkey": user,
            "max_cost_usd": str(max_cost_usd),
            "network": network,
        }

    def _paid_result(
        self,
        operation: str,
        http_status: int | None,
        data: Any,
        latency_ms: int | None,
        err: str | None,
    ) -> PaidCallResult:
        """Classify a paid response, record a receipt and return the result."""
        ok = bool(http_status and 200 <= http_status < 300)
        cost: str | None = None
        if isinstance(data, dict):
            for key in ("cost_usd", "price_usd", "charged_usd", "cost"):
                val = data.get(key)
                if isinstance(val, (str, int, float)) and str(val).strip() not in ("", "None"):
                    cost = str(val)
                    break
        if err:
            notes = err
        elif ok:
            notes = None
        else:
            notes = f"http_{http_status}"
        payment_status = "not_charged"
        if ok:
            payment_status = "charged_service_credit" if cost else "unknown"
        self._record_call(
            operation=operation,
            http_status=http_status,
            latency_ms=latency_ms,
            verification="http_observation",
            notes=notes,
            cost_usd_reported=cost,
            cost_source="body" if cost else ("none_unavailable" if ok else "none_error"),
            payment_status=payment_status,
        )
        return PaidCallResult(
            service=self.ref.display_name,
            netuid=self.netuid,
            operation=operation,
            http_status=http_status,
            latency_ms=latency_ms,
            cost_usd_reported=cost,
            payment_status=payment_status,
            data=data,
            error=None if ok else _error_message(http_status, data),
        )

    def _public_get(self, url: str, *, operation: str) -> tuple[int | None, Any, int | None]:
        """Unsigned GET with the same URL checks and ledger recording."""
        ensure_safe_service_url(url)
        status, data, latency_ms, err = self._http_get(url)
        self._record_call(
            operation=operation,
            http_status=status,
            latency_ms=latency_ms,
            verification="http_observation",
            notes=err,
        )
        return status, data, latency_ms

    # --- balance (generic, manifest-driven) --------------------------------------
    def balance(self) -> BalanceResult:
        url = self.ref.balance_url or self.fallback_balance_url
        if not url:
            raise NotSupportedError(
                f"No balance endpoint declared for {self.ref.display_name}.",
                remediation=f"See `gammadesk show {self.netuid}` for the manifest's payment block.",
            )
        status, data, latency = self._signed_get(
            url, include_hotkey_query=self.balance_uses_hotkey_query, operation="balance"
        )
        res = BalanceResult(
            service=self.ref.display_name,
            netuid=self.netuid,
            hotkey=self.user_hotkey(),
            http_status=status,
            latency_ms=latency,
        )
        if isinstance(data, dict) and status and 200 <= status < 300:
            res.credited_usd = _s(data.get("credited_usd"))
            res.used_usd = _s(data.get("used_usd"))
            res.remaining_usd = _s(data.get("remaining_usd"))
            res.raw = data
            if res.hotkey and data.get("hotkey") == res.hotkey:
                res.verification = "signed_hotkey_echo"
            if self.recorder is not None:
                try:
                    self.recorder.record_balance_snapshot(
                        service=self.ref.display_name,
                        netuid=self.netuid,
                        user_hotkey=res.hotkey,
                        credited_usd=res.credited_usd,
                        used_usd=res.used_usd,
                        remaining_usd=res.remaining_usd,
                        raw=data,
                    )
                except Exception as exc:
                    logger.debug("snapshot record failed: %s", exc)
        else:
            res.error = _error_message(status, data)
        return res

    # --- models --------------------------------------------------------------------
    def models(self) -> list[dict]:
        raise NotSupportedError(
            f"{self.ref.display_name} does not expose a model catalog through GammaDesk.",
            remediation="Supported model catalogs: chutes (SN64), saygm (SN28), engy (SN53).",
        )


def _s(v) -> str | None:
    return None if v is None else str(v)


def _error_message(status: int | None, data: Any) -> str:
    if status is None:
        if isinstance(data, dict) and data.get("error"):
            return str(data["error"])[:160]
        return "network_error"
    detail = ""
    if isinstance(data, dict):
        detail = str(
            data.get("error") or data.get("detail") or data.get("message") or ""
        )[:120]
    return f"http_{status}" + (f": {detail}" if detail else "")

