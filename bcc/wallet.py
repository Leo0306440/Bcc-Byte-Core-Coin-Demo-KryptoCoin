"""Insecure, local-only wallet identities for BCC demonstrations.

These are random labels, not cryptographic wallets. No private keys, seed phrases,
signatures, or real cryptocurrency compatibility are implemented.
"""
from __future__ import annotations

from dataclasses import dataclass
import secrets


@dataclass(frozen=True)
class Wallet:
    """A demo wallet identified by a random address; it holds no secret key."""

    address: str

    @classmethod
    def create(cls) -> "Wallet":
        return cls(address=f"BCC-{secrets.token_hex(16)}")
