"""Pydantic models for gamma quotes and transaction plan previews."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class GammaQuote(BaseModel):
    network: str
    netuid: int
    amount_tao: str
    gamma: str
    gamma_usd_estimate: str
    alpha_burned: Optional[str] = None
    tao_value: Optional[str] = None
    raw: dict[str, str] = Field(default_factory=dict)
    quoted_at: str
    block: Optional[int] = None


class PlanPreview(BaseModel):
    """A transaction plan produced by the SDK. NEVER submitted by this build."""

    op: str
    summary: str
    signer: Optional[str] = None
    signer_address: Optional[str] = None
    fee: str
    effects: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    violations: list[str] = Field(default_factory=list)
    ok: bool
    args: dict[str, str] = Field(default_factory=dict)
    network: str
    created_at: str
    dry_run: bool = True
    status: str = "NOT EXECUTED - DRY RUN"
    policy: Optional[dict] = None
