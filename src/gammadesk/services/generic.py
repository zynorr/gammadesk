"""Manifest-driven adapter for services with a verified standard gamma balance endpoint.

No provider-specific class is needed when both hold:

- the manifest declares ``btauth/1`` with a gamma ``balance`` URL, and
- a live signed GET against that URL returned HTTP 200 and echoed the signing hotkey.

Which providers qualify is recorded in ``gammadesk.services.registry.GENERIC_BALANCE_NETUIDS``
with the date they were verified; the boolean says whether the provider expects
``?hotkey=<ss58>`` inside the signed request path (the two conventions seen in practice).
"""

from __future__ import annotations

from gammadesk.registry.models import NormalizedService
from gammadesk.services.base import BaseServiceAdapter


class ManifestBalanceAdapter(BaseServiceAdapter):
    """Balance-only adapter for manifest-declared endpoints verified to speak the gamma schema."""

    name = "gamma-balance"

    def __init__(
        self,
        ref: NormalizedService,
        *,
        wallet=None,
        recorder=None,
        uses_hotkey_query: bool = True,
    ) -> None:
        super().__init__(ref, wallet=wallet, recorder=recorder)
        self.balance_uses_hotkey_query = uses_hotkey_query
