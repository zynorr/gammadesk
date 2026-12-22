"""Gamma helpers: quote parsing, service resolution, authorization gate."""

from __future__ import annotations

import json
from decimal import Decimal

import pytest

from gammadesk.gamma.planner import resolve_service_for_spend
from gammadesk.gamma.quotes import _to_decimal
from gammadesk.registry.cache import RegistryCache
from gammadesk.registry.models import NormalizedService, RegistrySnapshot, ServiceEntry
from gammadesk.utils.errors import FinancialAuthorizationRequired, ValidationError
from gammadesk.wallet.safety import financial_execution_enabled, require_financial_authorization

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"


def _seed_cache(root):
    cache = RegistryCache(root)
    snap = RegistrySnapshot(
        scanned_at="2026-12-21T00:00:00Z",
        block=9770000,
        services={
            "22": ServiceEntry(
                netuid=22, subnet_name="Desearch", service_hotkey=DESEARCH_HK,
                manifest_url="https://www.desearch.ai/services.json", owner_flag=True,
            )
        },
    )
    cache.save_snapshot(snap)
    cache.save_normalized(
        [
            NormalizedService(
                netuid=22, subnet_name="Desearch", service_name="Desearch",
                service_hotkey=DESEARCH_HK, manifest_url="https://www.desearch.ai/services.json",
                gamma=True, btauth=True, balance_url="https://api.desearch.ai/desearch/balance",
                verification="manifest_ok", last_checked="2026-12-21T00:00:00Z",
            )
        ]
    )
    return cache


def test_resolve_service_for_spend(gd_home):
    cache = _seed_cache(gd_home / "cache")
    hk, label = resolve_service_for_spend(cache, 22, None)
    assert hk == DESEARCH_HK and label == "Desearch"
    assert resolve_service_for_spend(cache, 22, DESEARCH_HK)[0] == DESEARCH_HK
    with pytest.raises(ValidationError):
        resolve_service_for_spend(cache, 22, "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty")
    with pytest.raises(ValidationError):
        resolve_service_for_spend(cache, 999, None)


def test_authorization_gate(gd_home):
    assert financial_execution_enabled() is False
    with pytest.raises(FinancialAuthorizationRequired):
        require_financial_authorization({"action": "mint_gamma", "netuid": 22})
    auth = {
        "approved_by": "test-owner",
        "approved_at": "2026-12-22T00:00:00Z",
        "scope": {"action": "mint_gamma", "netuid": 22, "amount_tao": "0.01"},
    }
    (gd_home / "authorization.json").write_text(json.dumps(auth), encoding="utf-8")
    assert financial_execution_enabled() is True
    rec = require_financial_authorization({"action": "mint_gamma", "netuid": 22, "amount_tao": "0.01"})
    assert rec["approved_by"] == "test-owner"
    with pytest.raises(FinancialAuthorizationRequired):
        require_financial_authorization({"action": "mint_gamma", "netuid": 22, "amount_tao": "0.02"})


def test_executor_refuses_without_authorization(gd_home):
    from gammadesk.gamma.executor import execute_mint, execute_spend

    with pytest.raises(FinancialAuthorizationRequired):
        execute_mint(
            "finney", None, netuid=22, hotkey_ss58=DESEARCH_HK,
            amount_tao=Decimal("0.01"), daily_spend_cap_gamma=None,
        )
    with pytest.raises(FinancialAuthorizationRequired):
        execute_spend("finney", None, netuid=22, service_hotkey_ss58=DESEARCH_HK, amount_gamma=Decimal("0.5"))


def test_quote_decimal_parsing():
    assert _to_decimal("1.656949733") == Decimal("1.656949733")
    assert _to_decimal("4.416956308χ") == Decimal("4.416956308")
    assert _to_decimal("τ0.009974853") == Decimal("0.009974853")
    assert _to_decimal(None) is None
