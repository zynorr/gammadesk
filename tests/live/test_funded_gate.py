"""PLACEHOLDER for the funded micro-payment gate.

This test is DESELECTED by default (marker: financial_authorization_required).
It must only be run after the wallet owner explicitly authorizes the exact
micro-payment plan in docs/gamma-payments.md AND sets the authorization file.
GammaDesk itself never creates the authorization file.
"""

from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.financial_authorization_required


def test_funded_gate_requires_explicit_owner_authorization():
    assert os.environ.get("GAMMADESK_OWNER_AUTHORIZED") == "1", (
        "Funded gate is locked. Complete docs/gamma-payments.md authorization first."
    )
