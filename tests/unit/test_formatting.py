"""Presentation kit: escaping, headings, key/value blocks, tables, plan panel.

Untrusted manifest/service strings must render literally, nothing may raise a
Rich MarkupError, and tables must survive narrow widths without ANSI leaks.
"""

from __future__ import annotations

import io

import pytest
from rich.console import Console

from gammadesk.cli.formatting import (
    add_safe_row,
    console,
    harden_stream,
    headline,
    kv_block,
    muted,
    plan_panel,
    services_table,
    services_view,
    simple_table,
    text_block,
    verification_short,
)
from gammadesk.gamma.models import PlanPreview
from gammadesk.registry.models import NormalizedService


def _evil_service() -> NormalizedService:
    return NormalizedService(
        netuid=66,
        subnet_name="[bold red]evil[/bold red]",
        service_name="evil[",
        manifest_url="https://x.example/m.json",
        service_hotkey="k",
        gamma=True,
        btauth=True,
        balance_url="https://b.example/balance",
        verification="manifest_ok",
        last_checked="2026-12-22T00:00:00Z",
        category="[red]not-a-tag",
    )


def _capture(renderable) -> str:
    with console.capture() as cap:
        console.print(renderable)
    return cap.get()


def test_services_table_renders_hostile_names_literally():
    out = _capture(services_table([_evil_service()]))
    assert "evil" in out  # rendered; no MarkupError raised
    assert "Paid services (1)" in out


def test_kv_block_escapes_keys_values_and_title():
    with console.capture() as cap:
        kv_block([("k", "[bold]x[/bold] ["), ("empty", None)], title="T [dim]x")
    out = cap.get()
    assert "[bold]x[/bold]" in out
    assert "T [dim]x" in out
    assert "-" in out


def test_headline_escapes_the_name():
    with console.capture() as cap:
        headline("[red]evil[/red]", "[green]ok[/green]")
    out = cap.get()
    assert "[red]evil[/red]" in out  # name rendered literally


def test_muted_and_text_block_escape_untrusted_text():
    with console.capture() as cap:
        muted("a [b] c")
        text_block("D", "[red]x[/red]")
    out = cap.get()
    assert "a [b] c" in out
    assert "[red]x[/red]" in out


def test_add_safe_row_escapes_cells():
    t = simple_table("t", ["a", "b"])
    add_safe_row(t, "[red]x", None)
    out = _capture(t)
    assert "[red]x" in out


def test_plan_panel_escapes_untrusted_args_and_effects():
    preview = PlanPreview(
        op="mint_gamma",
        summary="mint [red]gamma[/red]",
        fee="τ0.000663",
        effects=["effect [link=evil]click[/link]"],
        warnings=[],
        violations=[],
        ok=True,
        args={"service": "[blue]x", "netuid": "22"},
        network="finney",
        created_at="2026-12-22T00:00:00Z",
    )
    out = _capture(plan_panel(preview))
    assert "mint" in out and "effect" in out  # rendered without MarkupError


def test_tables_render_at_narrow_width_without_ansi():
    buf = io.StringIO()
    narrow = Console(width=50, file=buf)
    svc = _evil_service()
    svc.service_name = "x" * 120
    narrow.print(services_table([svc], width=50))
    narrow.print(simple_table("T", ["a", "b"]))
    out = buf.getvalue()
    assert out.count("x") >= 100  # long name folded, not truncated
    assert "…" not in out
    assert "[" not in out  # non-terminal output carries no ANSI escapes


def test_plain_capture_has_no_ansi_codes():
    with console.capture() as cap:
        headline("X", "[green]ok[/green]")
    assert "[" not in cap.get()


def test_verification_short_labels():
    assert verification_short("signed_hotkey_echo") == "hotkey-echo"
    assert verification_short("http_observation") == "observed"
    assert verification_short("legacy_value") == "legacy_value"


def test_kv_block_folds_long_value_at_narrow_width(monkeypatch):
    monkeypatch.setattr(console, "width", 50)
    with console.capture() as cap:
        kv_block([("key", "y" * 90)])
    out = cap.get()
    assert out.count("y") >= 90  # folded, not truncated
    assert "[" not in out


def test_harden_stream_replaces_unencodable_characters():
    bad = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", errors="strict")
    with pytest.raises(UnicodeEncodeError):
        bad.write("τ")
    buf = io.BytesIO()
    w = io.TextIOWrapper(buf, encoding="cp1252", errors="strict")
    harden_stream(w)
    w.write("τ ok")
    w.flush()
    assert "? ok" in buf.getvalue().decode("cp1252")


def test_legacy_cp1252_stream_gets_ascii_boxes_and_no_crash():
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="cp1252", errors="strict")
    harden_stream(stream)
    legacy = Console(width=70, file=stream)
    legacy.print(services_table([_evil_service()]))
    stream.flush()
    out = raw.getvalue().decode("cp1252")
    assert "━" not in out  # Rich substitutes ASCII rules for non-UTF encodings
    assert "ok" in out


def test_services_view_is_compact_below_64_columns():
    compact = services_view([_evil_service()], width=50)
    assert isinstance(compact, str)
    assert "evil" in compact and "Manifest" not in compact
    table = services_view([_evil_service()], width=120)
    assert not isinstance(table, str)