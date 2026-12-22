"""Logging with sensitive-value redaction.

GammaDesk never logs full signatures, API keys or wallet secrets. A regex
based redaction filter scrubs anything that looks like a credential from log
records. Structured debug logging goes to stderr; the CLI supplies its own
Rich output on stdout.
"""

from __future__ import annotations

import logging
import os
import re
import sys

_REDACT_PATTERNS = [
    # btauth signature header values and anything labelled signature
    re.compile(r"(X-Bittensor-Signature|signature)(\s*[:=]\s*)(\S+)", re.IGNORECASE),
    # bearer / api keys / sk- keys
    re.compile(r"(Authorization|X-Api-Key|api[_-]?key)(\s*[:=]\s*)(\S+)", re.IGNORECASE),
    re.compile(r"\b(sk-[A-Za-z0-9_\-]{6,})\b"),
    # long hex strings that could be signed payload material
    re.compile(r"\b0x[0-9a-fA-F]{64,}\b"),
]

REDACTED = "[REDACTED]"


def redact(text: str) -> str:
    """Scrub credential-looking substrings from arbitrary text."""
    out = text
    for pat in _REDACT_PATTERNS:
        if pat.groups >= 3:
            out = pat.sub(lambda m: f"{m.group(1)}{m.group(2)}{REDACTED}", out)
        else:
            out = pat.sub(REDACTED, out)
    return out


def redact_headers(headers: dict) -> dict:
    """Return a log-safe copy of request headers."""
    safe = {}
    for k, v in headers.items():
        kl = k.lower()
        if kl in ("x-bittensor-signature", "authorization", "x-api-key"):
            v = (v[:10] + "…" + REDACTED) if isinstance(v, str) and len(v) > 10 else REDACTED
        safe[k] = v
    return safe


class _RedactionFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            record.msg = redact(str(record.msg))
            if record.args:
                record.args = tuple(
                    redact(a) if isinstance(a, str) else a for a in record.args
                )
        except Exception:
            # Redaction must never suppress a log record.
            pass  # nosec B110
        return True


def setup_logging(level: str | None = None) -> logging.Logger:
    lvl = (level or os.environ.get("GAMMADESK_LOG_LEVEL", "INFO")).upper()
    logger = logging.getLogger("gammadesk")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        handler.addFilter(_RedactionFilter())
        logger.addHandler(handler)
        logger.propagate = False
    logger.setLevel(getattr(logging, lvl, logging.INFO))
    return logger


logger = logging.getLogger("gammadesk")
