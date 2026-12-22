"""Pydantic models for the on-chain services registry and normalized manifests."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class Endpoint(BaseModel):
    type: Optional[str] = None
    name: Optional[str] = None
    endpoint: Optional[str] = None
    spec: Optional[str] = None
    models: Optional[str] = None
    pricing: Optional[str] = None


class Payment(BaseModel):
    type: Optional[str] = None
    signature: Optional[str] = None
    balance: Optional[str] = None
    terms: Optional[str] = None


class ServiceEntry(BaseModel):
    """One entry in the on-chain `services` storage for a netuid."""

    netuid: int
    subnet_name: Optional[str] = None
    service_hotkey: str
    manifest_url: str
    owner_flag: Optional[bool] = None


class RegistrySnapshot(BaseModel):
    block: Optional[int] = None
    scanned_at: str
    subnet_count: Optional[int] = None
    tao_usd_price: Optional[dict] = None
    services: dict[str, ServiceEntry] = Field(default_factory=dict)

    def find(self, target: str | int) -> ServiceEntry | None:
        """Resolve by netuid (int or numeric string) or by subnet-name match."""
        try:
            nid = int(target)
            return self.services.get(str(nid))
        except (TypeError, ValueError):
            pass
        needle = str(target).strip().lower()
        for e in self.services.values():
            if e.subnet_name and e.subnet_name.lower() == needle:
                return e
        for e in self.services.values():
            if e.subnet_name and needle in e.subnet_name.lower():
                return e
        return None


#: Verification classes. Only `manifest_ok` means gamma + balance URL present.
#: `manifest_stale_cache` means fetch failed and the last-known-good cached body
#: was served instead (labelled explicitly; never presented as fresh).
VERIFICATION_OK = "manifest_ok"
VERIFICATION_PARTIAL = "manifest_partial"
VERIFICATION_HTML = "html_not_manifest"
VERIFICATION_NOT_JSON = "unparseable_not_json"
VERIFICATION_JSON_ERROR = "json_parse_error"
VERIFICATION_NOT_OBJECT = "json_not_object"
VERIFICATION_OVERSIZE = "rejected_oversize"
VERIFICATION_UNREACHABLE = "unreachable"
VERIFICATION_STALE = "manifest_stale_cache"


class NormalizedService(BaseModel):
    netuid: int
    subnet_name: Optional[str] = None
    service_name: Optional[str] = None
    service_hotkey: str
    manifest_url: str
    manifest_final_url: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    manifest_version: Optional[int] = None
    endpoints: list[Endpoint] = Field(default_factory=list)
    payments: list[Payment] = Field(default_factory=list)
    gamma: bool = False
    btauth: bool = False
    balance_url: Optional[str] = None
    pricing_url: Optional[str] = None
    docs_url: Optional[str] = None
    publisher_onchain_match: Optional[bool] = None
    url_safety_issues: list[str] = Field(default_factory=list)
    verification: str = VERIFICATION_UNREACHABLE
    error: Optional[str] = None
    last_checked: str
    owner_flag: Optional[bool] = None

    @property
    def display_name(self) -> str:
        return self.service_name or self.subnet_name or f"SN{self.netuid}"

    @property
    def balance_supported(self) -> bool:
        return bool(self.gamma and self.balance_url)
