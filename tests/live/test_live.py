"""Live tests against finney and real service endpoints (zero funds required).

Run with:  RUN_LIVE=1 pytest -m live
Every paid operation is excluded; these tests only read/sign/plan.
"""

from __future__ import annotations

import contextlib
import io
import os
from decimal import Decimal

import pytest

pytestmark = pytest.mark.live

if os.environ.get("RUN_LIVE") != "1":
    pytest.skip("live tests disabled: set RUN_LIVE=1", allow_module_level=True)

DESEARCH_HK = "5CUu1QhvrfyMDBELUPJLt4c7uJFbi7TKqDHkS1Zz41oD4dyP"
CHUTES_HK = "5CS3g6nVJM6ouns8n9buN9CzFf2C1YDHVcVGRcxoirKs2xbV"
SAYGM_HK = "5Evgh9QTXJLxYLusVy3tcY5S6Z3GgRSNDb9AzXUchX5dco3P"
ENGY_HK = "5DXSBCCKH5ENuyHFNaAvtaMfbhEEWpjSJB4rzc4mJfsc1uvJ"
HIPPIUS_HK = "5G1Qj93Fy22grpiGKq6BEvqqmS2HVRs3jaEdMhq9absQzs6g"
TARGON_HK = "5ERJLYPFSqWb7pv2NF64AnGjz5dL6DmJrsQ9WjiWy7ANrsJ8"


@pytest.fixture(scope="module")
def live_wallet(tmp_path_factory):
    import bittensor as bt

    p = tmp_path_factory.mktemp("wallets")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        w = bt.wallets.create(name="gdlive", hotkey="gdlive", path=str(p), use_password=False)
    return w


def _ref(netuid, name, hk, balance_url):
    from gammadesk.registry.models import NormalizedService

    return NormalizedService(
        netuid=netuid, subnet_name=name, service_name=name, service_hotkey=hk,
        manifest_url="https://example.invalid/manifest", gamma=True, btauth=True,
        balance_url=balance_url, verification="manifest_ok", last_checked="live-test",
    )


def _adapter(ref, wallet):
    from gammadesk.services.registry import ADAPTERS, adapter_key_for

    return ADAPTERS[adapter_key_for(ref)](ref, wallet=wallet, recorder=None)


def test_finney_block():
    import bittensor as bt

    assert bt.Subtensor("finney").block > 0


def test_manifest_fetch_live():
    from gammadesk.registry.fetcher import HttpFetcher

    res = HttpFetcher().fetch("https://www.desearch.ai/services.json")
    assert res.status == 200 and res.body and b"Desearch" in res.body


@pytest.mark.parametrize(
    "name,hk,url",
    [
        ("desearch", DESEARCH_HK, "https://api.desearch.ai/desearch/balance"),
        ("chutes", CHUTES_HK, "https://api.chutes.ai/gamma/balance"),
        ("saygm", SAYGM_HK, "https://api.saygm.com/balance"),
        ("engy", ENGY_HK, "https://api.engy.ai/gamma/balance"),
        ("hippius", HIPPIUS_HK, "https://api.hippius.com/api/billing/gamma/balance"),
        ("targon", TARGON_HK, "https://api.targon.com/tha/v3/me/balance"),
    ],
)
def test_six_signed_balances(live_wallet, name, hk, url):
    netuid = {"desearch": 22, "chutes": 64, "saygm": 28, "engy": 53, "hippius": 75, "targon": 4}[name]
    a = _adapter(_ref(netuid, name, hk, url), live_wallet)
    res = a.balance()
    if res.http_status == 429 and "new_account_limit" in (res.error or ""):
        # Service-side rate limit on brand-new hotkeys (the live suite uses an
        # ephemeral wallet each run). Not an auth/transport failure; skip honestly.
        pytest.skip(f"{name}: service rate-limit for new hotkeys (429 new_account_limit)")
    assert res.http_status == 200, res.error
    assert res.error is None
    assert res.verification == "signed_hotkey_echo"
    assert res.hotkey == live_wallet.hotkey.ss58_address
    assert res.remaining_usd is not None


def test_chutes_models_signed(live_wallet):
    a = _adapter(_ref(64, "chutes", CHUTES_HK, "https://api.chutes.ai/gamma/balance"), live_wallet)
    rows = a.models()
    assert len(rows) > 0
    assert any(r.get("input_usd_per_mtok") is not None for r in rows)


def test_public_model_catalogs():
    from gammadesk.services.desearch import DesearchAdapter
    from gammadesk.services.engy import EngyAdapter
    from gammadesk.services.saygm import SayGMAdapter

    assert len(SayGMAdapter(_ref(28, "saygm", SAYGM_HK, "https://api.saygm.com/balance")).models()) > 0
    assert len(EngyAdapter(_ref(53, "engy", ENGY_HK, "https://api.engy.ai/gamma/balance")).models()) > 0
    d = DesearchAdapter(_ref(22, "desearch", DESEARCH_HK, "https://api.desearch.ai/desearch/balance"))
    assert d.web_search_unit_cost_usd() is not None


def test_gamma_quote_live():
    import bittensor as bt

    from gammadesk.gamma.quotes import quote_mint

    sub = bt.Subtensor("finney")
    q = quote_mint(sub, "finney", 22, Decimal("0.01"))
    assert Decimal(q.gamma) > 0


def test_plan_mint_dry_run_live(live_wallet):
    from gammadesk.gamma.planner import plan_mint

    preview = plan_mint(
        "finney",
        live_wallet,
        live_wallet.hotkey.ss58_address,
        netuid=22,
        amount_tao=Decimal("0.01"),
        daily_spend_cap_gamma=Decimal("0.5"),
    )
    assert preview.dry_run is True
    assert preview.status.startswith("NOT EXECUTED")
    assert preview.fee  # e.g. τ0.000663046
    assert preview.effects


def test_plan_spend_dry_run_live_needs_no_deposit(live_wallet, gd_home):
    """Plan should refuse cleanly (violation) because the ephemeral wallet has no deposit."""
    from gammadesk.gamma.planner import plan_spend
    from gammadesk.registry.cache import RegistryCache
    from gammadesk.registry.models import NormalizedService, RegistrySnapshot, ServiceEntry

    cache = RegistryCache(gd_home / "cache")
    cache.save_snapshot(
        RegistrySnapshot(
            scanned_at="live-test",
            block=0,
            services={"22": ServiceEntry(netuid=22, subnet_name="Desearch", service_hotkey=DESEARCH_HK, manifest_url="https://www.desearch.ai/services.json")},
        )
    )
    cache.save_normalized(
        [NormalizedService(netuid=22, subnet_name="Desearch", service_name="Desearch", service_hotkey=DESEARCH_HK, manifest_url="https://www.desearch.ai/services.json", gamma=True, btauth=True, balance_url="https://api.desearch.ai/desearch/balance", verification="manifest_ok", last_checked="live-test")]
    )
    preview = plan_spend(
        "finney", live_wallet, cache, netuid=22, amount_gamma=Decimal("0.5"), service_hotkey=None
    )
    assert preview.dry_run is True
    assert preview.status.startswith("NOT EXECUTED")
    # violation expected: no deposit at this fresh hotkey
    assert preview.ok is False
    assert any("deposit" in v.lower() for v in preview.violations)
