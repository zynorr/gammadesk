"""Unit tests for validation primitives (SS58 checksum, netuid, decimals)."""

from __future__ import annotations

import pytest

from gammadesk.utils.errors import ValidationError
from gammadesk.utils.validation import (
    b58decode,
    is_valid_ss58,
    parse_positive_decimal,
    validate_min_gamma_spend,
    validate_netuid,
    validate_ss58,
)

ALICE = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
BOB = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"
ED_ALICE = "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu"
RPROBE_HOTKEY = "5H1VuT9XA5skWY3giNqtgz9nRX2McvRc5e1mfMXP15ES9u5s"


def test_b58decode_returns_bytes():
    raw = b58decode(ALICE)
    assert isinstance(raw, bytes)
    assert len(raw) == 35  # 1-byte prefix + 32-byte account + 2-byte checksum


@pytest.mark.parametrize("addr", [ALICE, BOB, ED_ALICE, RPROBE_HOTKEY])
def test_valid_ss58_addresses(addr):
    assert is_valid_ss58(addr)
    assert validate_ss58(addr) == addr


@pytest.mark.parametrize(
    "addr",
    [
        "",
        "not-an-address",
        ALICE[:-1] + ("A" if ALICE[-1] != "A" else "B"),  # last char tampered -> checksum fail
        BOB[:-2],  # truncated
        "5" + "1" * 47,
    ],
)
def test_invalid_ss58_addresses(addr):
    assert not is_valid_ss58(addr)
    with pytest.raises(ValidationError):
        validate_ss58(addr)


def test_netuid_bounds():
    assert validate_netuid(22) == 22
    assert validate_netuid(65535) == 65535
    with pytest.raises(ValidationError):
        validate_netuid(-1)
    with pytest.raises(ValidationError):
        validate_netuid(65536)
    with pytest.raises(ValidationError):
        validate_netuid(0)  # root has no gamma services
    assert validate_netuid(0, allow_root=True) == 0


def test_positive_decimal_parsing():
    assert str(parse_positive_decimal("0.01")) == "0.01"
    assert str(parse_positive_decimal("1")) == "1"
    for bad in ["0", "-1", "abc", "", "nan", "inf"]:
        with pytest.raises(ValidationError):
            parse_positive_decimal(bad)


def test_min_gamma_spend_rule():
    assert str(validate_min_gamma_spend(parse_positive_decimal("0.1"))) == "0.1"
    with pytest.raises(ValidationError):
        validate_min_gamma_spend(parse_positive_decimal("0.05"))
