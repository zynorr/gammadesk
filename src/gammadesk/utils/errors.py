"""Typed errors with remediation hints and stable CLI exit codes.

Exit codes:
    0  success
    1  unexpected internal error
    2  validation / usage error
    3  network / chain / service error
    4  financial authorization required (execution disabled)
    5  security violation (unsafe URL, policy rejection, ...)
"""

from __future__ import annotations

EXIT_OK = 0
EXIT_INTERNAL = 1
EXIT_VALIDATION = 2
EXIT_NETWORK = 3
EXIT_FINANCIAL = 4
EXIT_SECURITY = 5


class GammaDeskError(Exception):
    """Base error. Carries a human remediation hint (v11-style)."""

    exit_code: int = EXIT_INTERNAL

    def __init__(self, message: str, *, remediation: str | None = None):
        super().__init__(message)
        self.message = message
        self.remediation = remediation


class ValidationError(GammaDeskError):
    exit_code = EXIT_VALIDATION


class NetworkError(GammaDeskError):
    exit_code = EXIT_NETWORK


class ChainError(GammaDeskError):
    exit_code = EXIT_NETWORK


class ServiceError(GammaDeskError):
    exit_code = EXIT_NETWORK


class SecurityViolation(GammaDeskError):
    exit_code = EXIT_SECURITY


class FinancialAuthorizationRequired(GammaDeskError):
    """Raised whenever a state-changing or paid operation is attempted without
    a wallet-owner authorization file matching the exact operation scope."""

    exit_code = EXIT_FINANCIAL


class NotSupportedError(GammaDeskError):
    exit_code = EXIT_VALIDATION
