"""Shared CLI helpers: error boundary, cache access, wallet loading."""

from __future__ import annotations

import functools

import typer
from rich.panel import Panel

from gammadesk.cli.formatting import console, console_err, esc
from gammadesk.utils.errors import GammaDeskError, ValidationError


def _emit_json_error(exc_type: str, message: str, remediation: str | None, code: int) -> None:
    """One JSON error document on stdout plus a one-line human note on stderr."""
    print_json(
        {
            "error": {
                "type": exc_type,
                "message": message,
                "remediation": remediation,
                "exit_code": code,
            }
        }
    )
    line = f"{exc_type}: {message}"
    if remediation:
        line += f" (remediation: {remediation})"
    console_err.print(esc(line))


def handle_errors(fn):
    """Convert GammaDeskError into a clean panel + stable exit code.

    With ``--json`` the failure is a single JSON document on stdout (plus a one-line
    note on stderr) instead of a Rich panel, so stdout stays machine-parseable.
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        json_mode = bool(kwargs.get("json_out"))
        try:
            return fn(*args, **kwargs)
        except GammaDeskError as exc:
            if json_mode:
                _emit_json_error(type(exc).__name__, exc.message, exc.remediation, exc.exit_code)
                raise typer.Exit(code=exc.exit_code) from exc
            body = f"[bold red]{exc.message}[/bold red]"
            if exc.remediation:
                body += f"\n[dim]remediation:[/dim] {exc.remediation}"
            console.print(Panel(body, title="error", border_style="red"))
            raise typer.Exit(code=exc.exit_code) from exc
        except typer.Exit:
            raise
        except KeyboardInterrupt:
            if json_mode:
                _emit_json_error("KeyboardInterrupt", "interrupted", None, 130)
            else:
                console.print("[dim]interrupted[/dim]")
            raise typer.Exit(code=130) from None
        except Exception as exc:  # last-resort: no traceback for normal CLI use
            if json_mode:
                _emit_json_error(type(exc).__name__, str(exc)[:300], None, 1)
            else:
                console.print(
                    Panel(
                        f"[bold red]{type(exc).__name__}: {str(exc)[:300]}[/red]\n"
                        "[dim]Set GAMMADESK_LOG_LEVEL=DEBUG for structured logs.[/dim]",
                        title="unexpected error",
                        border_style="red",
                    )
                )
            raise typer.Exit(code=1) from exc

    return wrapper


def get_cache():
    from gammadesk.registry.cache import RegistryCache

    return RegistryCache()


def cached_services_or_fail():
    cache = get_cache()
    services = cache.load_normalized()
    if not services:
        raise ValidationError(
            "No cached service catalog.",
            remediation="Run `gammadesk discover` first (network required once).",
        )
    return cache, services


def selected_wallet_or_fail():
    from gammadesk.wallet import manager as wallet_manager
    from gammadesk.wallet.identity import load_wallet

    if not wallet_manager.get_selection()[0]:
        raise ValidationError(
            "No wallet selected.",
            remediation="Run `gammadesk wallet list` then `gammadesk wallet select <wallet> --hotkey <hotkey>`.",
        )
    return load_wallet()


def print_json(obj) -> None:
    console.print_json(data=obj)
