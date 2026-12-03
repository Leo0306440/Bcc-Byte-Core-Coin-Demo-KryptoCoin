"""Small, inspectable proof-of-work blockchain for educational use.

This module intentionally favors clarity over performance. It is a local
simulation, not a production cryptocurrency implementation.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any


GENESIS_PREVIOUS_HASH = "0" * 64
MAX_DIFFICULTY = 6


def _canonical_json(value: Any) -> str:
    """Serialize values consistently so every node hashes identical bytes."""
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


@dataclass
class Block:
    """A block containing demonstration data and a proof-of-work nonce."""

    index: int
    timestamp: str
    data: dict[str, Any]
    previous_hash: str
    difficulty: int
    nonce: int = 0
    hash: str = ""

    def hash_payload(self) -> dict[str, Any]:
        """Return exactly the fields covered by the block hash."""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "difficulty": self.difficulty,
            "nonce": self.nonce,
        }

    def calculate_hash(self) -> str:
        encoded = _canonical_json(self.hash_payload()).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def has_valid_proof(self) -> bool:
        if not 0 <= self.difficulty <= MAX_DIFFICULTY:
            return False
        return (
            self.hash == self.calculate_hash()
            and self.hash.startswith("0" * self.difficulty)
        )

    def to_dict(self) -> dict[str, Any]:
        return {**self.hash_payload(), "hash": self.hash}


class Blockchain:
    """An in-memory chain with a simple proof-of-work consensus rule."""

    def __init__(self, difficulty: int = 3) -> None:
        if not 0 <= difficulty <= MAX_DIFFICULTY:
            raise ValueError(f"difficulty must be between 0 and {MAX_DIFFICULTY}")
        self.difficulty = difficulty
        self.blocks: list[Block] = [self._create_genesis_block()]

    @staticmethod
    def _create_genesis_block() -> Block:
        block = Block(
            index=0,
            timestamp="2026-01-01T00:00:00+00:00",
            data={"type": "genesis", "message": "BCC demonstration chain"},
            previous_hash=GENESIS_PREVIOUS_HASH,
            difficulty=0,
        )
        block.hash = block.calculate_hash()
        return block

    @property
    def latest_block(self) -> Block:
        return self.blocks[-1]

    def mine_block(self, data: dict[str, Any]) -> Block:
        """Mine and append a block. The input data is copied before storage."""
        if not isinstance(data, dict):
            raise TypeError("block data must be a dictionary")

        block = Block(
            index=len(self.blocks),
            timestamp=datetime.now(timezone.utc).isoformat(),
            data=json.loads(_canonical_json(data)),
            previous_hash=self.latest_block.hash,
            difficulty=self.difficulty,
        )

        target = "0" * block.difficulty
        while True:
            candidate_hash = block.calculate_hash()
            if candidate_hash.startswith(target):
                block.hash = candidate_hash
                break
            block.nonce += 1

        self.blocks.append(block)
        return block

    def validate(self) -> tuple[bool, str]:
        """Validate block links, indexes, stored hashes and proof of work."""
        if not self.blocks:
            return False, "The chain is empty."

        genesis = self.blocks[0]
        if (
            genesis.index != 0
            or genesis.previous_hash != GENESIS_PREVIOUS_HASH
            or genesis.hash != genesis.calculate_hash()
        ):
            return False, "Genesis block is invalid."

        for position, block in enumerate(self.blocks[1:], start=1):
            previous = self.blocks[position - 1]

            if block.index != position:
                return False, f"Block {position} has an invalid index."
            if block.previous_hash != previous.hash:
                return False, f"Block {position} has an invalid previous-hash link."
            if not block.has_valid_proof():
                return False, f"Block {position} has an invalid hash or proof of work."

        return True, "Blockchain is valid."

    def to_dict(self) -> dict[str, Any]:
        return {
            "chain_length": len(self.blocks),
            "difficulty": self.difficulty,
            "valid": self.validate()[0],
            "blocks": [block.to_dict() for block in self.blocks],
        }
