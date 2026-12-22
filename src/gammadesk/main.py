"""GammaDesk entry point."""

from __future__ import annotations

import sys

from gammadesk.cli.commands import app
from gammadesk.cli.formatting import harden_stream
from gammadesk.utils.logging import setup_logging


def main() -> None:
    harden_stream(sys.stdout)
    harden_stream(sys.stderr)
    setup_logging()
    app()


if __name__ == "__main__":
    main()