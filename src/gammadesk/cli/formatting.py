"""Rich terminal formatting for GammaDesk.

Manifest-derived and service-derived strings are untrusted: every dynamic value
is escaped (`rich.markup.escape`) before being placed into markup strings or
table cells, so a hostile manifest can neither inject terminal styling nor
crash the CLI with a Rich markup error.
"""

from __future__ import annotations

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console(highlight=False)
#: Human-readable diagnostics that must not pollute machine-readable stdout.
console_err = Console(stderr=True, highlight=False)

_BADGES = {
    "manifest_ok": ("ok", "green"),
    "manifest_partial": ("partial", "yellow"),
    "manifest_stale_cache": ("stale-cache", "yellow"),
    "html_not_manifest": ("html", "red"),
    "unparseable_not_json": ("not-json", "red"),
    "json_parse_error": ("bad-json", "red"),
    "json_not_object": ("bad-json", "red"),
    "rejected_oversize": ("oversize", "red"),
    "unreachable": ("unreachable", "red"),
}

_CHECK = {"y": ("yes", "green"), "n": ("no", "dim"), "?": ("?", "dim")}


def esc(v) -> str:
    """Escape an untrusted value for Rich markup; render missing values as '-'."""
    if v is None or v == "":
        return "-"
    return escape(str(v))


def badge(verification: str) -> str:
    text, style = _BADGES.get(verification, (verification, "white"))
    return f"[{style}]{escape(text)}[/{style}]"


def yn(flag: bool | None) -> str:
    if flag is None:
        return "[dim]?[/dim]"
    text, style = _CHECK["y" if flag else "n"]
    return f"[{style}]{text}[/{style}]"


def services_table(services: list) -> Table:
    t = Table(
        title=f"Bittensor paid services — {len(services)} from on-chain registry (cached catalog)",
        box=box.SIMPLE_HEAVY,
        header_style="bold cyan",
        pad_edge=False,
    )
    t.add_column("SN", justify="right", style="bold")
    t.add_column("Service")
    t.add_column("Category", style="dim")
    t.add_column("Manifest", justify="left")
    t.add_column("gamma", justify="center")
    t.add_column("btauth", justify="center")
    t.add_column("balance", justify="center")
    t.add_column("checked", style="dim")
    for s in services:
        t.add_row(
            str(s.netuid),
            esc(s.display_name),
            esc(s.category),
            badge(s.verification),
            yn(s.gamma),
            yn(s.btauth),
            yn(bool(s.balance_url)),
            esc((s.last_checked or "")[5:16].replace("T", " ")),
        )
    return t


def verification_counts(services: list) -> dict:
    out: dict[str, int] = {}
    for s in services:
        out[s.verification] = out.get(s.verification, 0) + 1
    return out


def kv_panel(title: str, pairs: list[tuple[str, object]], *, border: str = "cyan") -> Panel:
    lines = []
    for k, v in pairs:
        lines.append(Text.from_markup(f"[bold]{escape(str(k))}:[/bold] {esc(v)}"))
    body = Text("\n").join(lines) if lines else Text("(empty)")
    return Panel(body, title=title, title_align="left", border_style=border, box=box.ROUNDED)


def simple_table(title: str, columns: list[str]) -> Table:
    t = Table(title=title, box=box.SIMPLE_HEAVY, header_style="bold cyan")
    for c in columns:
        t.add_column(c)
    return t


def add_safe_row(table: Table, *cells) -> None:
    """Add a row with every cell escaped (use for any untrusted data)."""
    table.add_row(*[esc(c) for c in cells])


def plan_panel(preview) -> Panel:
    lines = [
        f"[bold]op:[/bold] {esc(preview.op)}",
        f"[bold]summary:[/bold] {esc(preview.summary)}",
        f"[bold]network:[/bold] {esc(preview.network)}",
        f"[bold]signer:[/bold] {esc(preview.signer)} ({esc(preview.signer_address)})",
        f"[bold]fee:[/bold] {esc(preview.fee)}",
        f"[bold]status:[/bold] [bold yellow]{esc(preview.status)}[/bold yellow]",
    ]
    for e in preview.effects:
        lines.append(f"  [cyan]effect[/cyan] {esc(e)}")
    for w in preview.warnings:
        lines.append(f"  [yellow]warning[/yellow] {esc(w)}")
    for v in preview.violations:
        lines.append(f"  [red]violation[/red] {esc(v)}")
    lines.append(f"[bold]plan ok:[/bold] {'yes' if preview.ok else 'no'}")
    if preview.args:
        lines.append(
            "[bold]args:[/bold] "
            + ", ".join(f"{escape(str(k))}={esc(v)}" for k, v in preview.args.items())
        )
    if preview.policy:
        lines.append("[dim]policy: " + esc(preview.policy.get("note", "")) + "[/dim]")
    return Panel(
        "\n".join(lines),
        title="TRANSACTION PLAN — DRY RUN — NO TRANSACTION BROADCAST",
        border_style="yellow",
        box=box.ROUNDED,
    )
