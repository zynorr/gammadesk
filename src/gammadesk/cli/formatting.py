"""Rich terminal formatting for GammaDesk.

One small presentation kit used by every command: a headline, titled key/value
blocks, tables with badges, muted footnotes and the dry-run plan panel.
Manifest- and service-derived strings are untrusted: every dynamic value goes
through ``rich.markup.escape`` before it enters markup or a table cell, so a
hostile manifest can neither inject terminal styling nor crash the CLI.
"""

from __future__ import annotations

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table


def harden_stream(stream) -> None:
    """Relax a legacy-encoded stream so non-encodable data does not crash output.

    Windows consoles and pipes using cp1252 (or similar) cannot encode characters
    that occur in Bittensor data (tau/chi amounts, em dashes in service names).
    Reconfiguring with errors="replace" keeps the CLI printing.
    """
    try:
        enc = (getattr(stream, "encoding", "") or "").lower().replace("-", "")
        if enc and enc not in ("utf8", "utf8sig"):
            stream.reconfigure(errors="replace")
    except Exception:
        pass  # nosec B110


# Rich renders ASCII boxes by itself when the stream encoding is not UTF-*; the
# only extra fallback needed is tolerant writing of non-encodable data (see main).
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

_VERIFICATION_SHORT = {
    "signed_hotkey_echo": "hotkey-echo",
    "http_observation": "observed",
    "error": "error",
}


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


def verification_short(value: str) -> str:
    """Short table label for a verification value; exports keep the full string."""
    return _VERIFICATION_SHORT.get(value, value)


# --- structure primitives -----------------------------------------------------

def headline(name: str, *parts: str) -> None:
    """Result headline: bold name followed by pre-rendered tags or badges."""
    line = f"[bold]{escape(str(name))}[/bold]"
    for part in parts:
        if part:
            line += f"  {part}"
    console.print(line)


def heading(text: str) -> None:
    console.print(f"[bold cyan]{escape(str(text))}[/bold cyan]")


def muted(text: object) -> None:
    console.print(f"[dim]{esc(text)}[/dim]")


def kv_block(pairs: list[tuple[str, object]], *, title: str | None = None) -> None:
    """Aligned key/value rows. A titled block is preceded by a blank line and heading."""
    if title is not None:
        console.print()
        heading(title)
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold", no_wrap=True)
    grid.add_column(overflow="fold")
    for key, value in pairs:
        grid.add_row(escape(str(key)), esc(value))
    console.print(grid)


def text_block(title: str, text: object) -> None:
    console.print()
    heading(title)
    console.print(esc(text))


# --- tables --------------------------------------------------------------------

_NARROW_WIDTH = 90


def services_table(services: list, *, width: int | None = None) -> Table:
    """Services table; drops secondary columns and folds names on narrow terminals."""
    narrow = (width or console.width) < _NARROW_WIDTH
    t = Table(
        title=f"Paid services ({len(services)})",
        box=box.SIMPLE_HEAVY,
        header_style="bold cyan",
        pad_edge=False,
    )
    t.add_column("SN", justify="right", style="bold", no_wrap=True)
    t.add_column("Service", overflow="fold")
    if not narrow:
        t.add_column("Category", style="dim", overflow="fold")
    t.add_column("Manifest", justify="left", no_wrap=True)
    t.add_column("gamma", justify="center", no_wrap=True)
    t.add_column("btauth", justify="center", no_wrap=True)
    if not narrow:
        t.add_column("balance", justify="center", no_wrap=True)
        t.add_column("checked", style="dim", no_wrap=True)
    for s in services:
        row = [str(s.netuid), esc(s.display_name)]
        if not narrow:
            row.append(esc(s.category))
        row += [badge(s.verification), yn(s.gamma), yn(s.btauth)]
        if not narrow:
            row.append(yn(bool(s.balance_url)))
            row.append(esc((s.last_checked or "")[5:16].replace("T", " ")))
        t.add_row(*row)
    return t


def services_view(services: list, *, width: int | None = None):
    """Services as a table, or compact lines below 64 columns."""
    width = width or console.width
    if width < 64:
        return "\n".join(
            f"{s.netuid:>4}  {esc(s.display_name)}  {badge(s.verification)}" for s in services
        )
    return services_table(services, width=width)


def verification_counts(services: list) -> dict:
    out: dict[str, int] = {}
    for s in services:
        out[s.verification] = out.get(s.verification, 0) + 1
    return out


def simple_table(title: str, columns: list[str], *, fold: tuple[str, ...] = ()) -> Table:
    """Plain table; columns named in ``fold`` wrap long values instead of truncating."""
    t = Table(title=title, box=box.SIMPLE_HEAVY, header_style="bold cyan")
    for c in columns:
        t.add_column(c, overflow="fold" if c in fold else "ellipsis")
    return t


def add_safe_row(table: Table, *cells) -> None:
    """Add a row with every cell escaped (use for any untrusted data)."""
    table.add_row(*[esc(c) for c in cells])


# --- financial preview -----------------------------------------------------------

def plan_panel(preview) -> Panel:
    lines = [
        f"[bold]operation:[/bold] {esc(preview.op)}",
        f"[bold]summary:[/bold] {esc(preview.summary)}",
        f"[bold]network:[/bold] {esc(preview.network)}",
        f"[bold]signer:[/bold] {esc(preview.signer)} ({esc(preview.signer_address)})",
        f"[bold]fee:[/bold] {esc(preview.fee)}",
        f"[bold]status:[/bold] [bold yellow]{esc(preview.status)}[/bold yellow]",
    ]
    for e in preview.effects:
        lines.append(f"  [cyan]effect[/cyan]    {esc(e)}")
    for w in preview.warnings:
        lines.append(f"  [yellow]warning[/yellow]   {esc(w)}")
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
        title="Transaction plan (dry run - not broadcast)",
        title_align="left",
        border_style="yellow",
        box=box.ROUNDED,
    )
