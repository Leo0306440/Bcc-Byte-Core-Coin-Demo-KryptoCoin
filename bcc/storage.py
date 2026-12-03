"""Local JSON persistence for the BCC educational demo (not secure storage)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Iterable

from .blockchain import Block, Blockchain
from .transaction import Transaction
from .wallet import Wallet

FORMAT_VERSION = 1


def save_state(path: str | Path, chain: Blockchain, wallets: Iterable[Wallet]) -> None:
    """Save the demo chain and wallet labels to a local JSON file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format_version": FORMAT_VERSION,
        "warning": "Local educational demo data only; not a real wallet or currency.",
        "difficulty": chain.difficulty,
        "blocks": [block.to_dict() for block in chain.blocks],
        "pending_transactions": [tx.to_dict() for tx in chain.pending_transactions],
        "wallets": [wallet.address for wallet in wallets],
    }
    fd, temporary_name = tempfile.mkstemp(prefix=target.name, suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, target)
    except Exception:
        try:
            os.unlink(temporary_name)
        except OSError:
            pass
        raise


def load_state(path: str | Path) -> tuple[Blockchain, list[Wallet]]:
    """Load and validate saved demo data. Invalid or incompatible files are rejected."""
    source = Path(path)
    payload = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("format_version") != FORMAT_VERSION:
        raise ValueError("unsupported or invalid BCC save-file format")

    chain = Blockchain(difficulty=payload["difficulty"])
    raw_blocks = payload.get("blocks")
    if not isinstance(raw_blocks, list) or not raw_blocks:
        raise ValueError("save file does not contain a blockchain")
    chain.blocks = [Block(**raw) for raw in raw_blocks]
    valid, reason = chain.validate()
    if not valid:
        raise ValueError(f"saved blockchain failed validation: {reason}")

    raw_wallets = payload.get("wallets", [])
    if not isinstance(raw_wallets, list):
        raise ValueError("wallet list is invalid")
    wallets: list[Wallet] = []
    seen: set[str] = set()
    for address in raw_wallets:
        if not Blockchain._valid_address(address) or address in seen:
            raise ValueError("save file contains an invalid or duplicate wallet address")
        wallets.append(Wallet(address))
        seen.add(address)

    raw_pending = payload.get("pending_transactions", [])
    if not isinstance(raw_pending, list):
        raise ValueError("pending transaction list is invalid")
    for raw in raw_pending:
        if not Blockchain._validate_transaction_record(raw):
            raise ValueError("save file contains an invalid pending transaction")
        tx = Transaction(**raw)
        if chain.get_available_balance(tx.sender) < tx.amount:
            raise ValueError("pending transactions spend more than the available demo balance")
        chain.pending_transactions.append(tx)

    return chain, wallets
