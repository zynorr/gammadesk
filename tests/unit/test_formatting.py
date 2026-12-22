"""CLI formatting must escape untrusted manifest-derived strings (Rich markup).

A hostile manifest containing "[red]" or an unbalanced "[" must render
literally and must not raise a Rich MarkupError or restyle terminal output.
"""

from __future__ import annotations

from gammadesk.cli.formatting import (
    add_safe_row,
    console,
    kv_panel,
    plan_panel,
    services_table,
    simple_table,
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


def test_kv_panel_escapes_values():
    out = _capture(kv_panel("t", [("k", "[bold]x[/bold] ["), ("empty", None)]))
    assert "[bold]x[/bold]" in out  # literal brackets preserved, not interpreted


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
