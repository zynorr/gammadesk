"""GammaDesk entry point."""

from __future__ import annotations

from gammadesk.cli.commands import app
from gammadesk.utils.logging import setup_logging


def main() -> None:
    setup_logging()
    app()


if __name__ == "__main__":
    main()
