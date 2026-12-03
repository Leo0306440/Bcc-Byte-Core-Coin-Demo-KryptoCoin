"""Small, inspectable proof-of-work blockchain for local BCC education.

This is an in-memory simulation, not a production cryptocurrency. Wallets are
random demo addresses without private keys or cryptographic signatures.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any

from .transaction import Transaction
from .wallet import Wallet


GENESIS_PREVIOUS_HASH = "0" * 64
MAX_DIFFICULTY = 6
DEMO_MINING_REWARD = 50
ADDRESS_PATTERN = re.compile(r"^BCC-[0-9a-f]{32}$")


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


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
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "difficulty": self.difficulty,
            "nonce": self.nonce,
        }

    def calculate_hash(self) -> str:
        return hashlib.sha256(_canonical_json(self.hash_payload()).encode("utf-8")).hexdigest()

    def has_valid_proof(self) -> bool:
        if not 0 <= self.difficulty <= MAX_DIFFICULTY:
            return False
        return self.hash == self.calculate_hash() and self.hash.startswith("0" * self.difficulty)

    def to_dict(self) -> dict[str, Any]:
        return {**self.hash_payload(), "hash": self.hash}


class Blockchain:
    """An in-memory chain with demo transactions and a simple proof-of-work rule."""

    def __init__(self, difficulty: int = 3) -> None:
        if not 0 <= difficulty <= MAX_DIFFICULTY:
            raise ValueError(f"difficulty must be between 0 and {MAX_DIFFICULTY}")
        self.difficulty = difficulty
        self.blocks: list[Block] = [self._create_genesis_block()]
        self.pending_transactions: list[Transaction] = []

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

    @staticmethod
    def create_wallet() -> Wallet:
        """Create a random demo address. This does not create a real key pair."""
        return Wallet.create()

    @staticmethod
    def _valid_address(address: str) -> bool:
        return isinstance(address, str) and ADDRESS_PATTERN.fullmatch(address) is not None

    def _confirmed_balances(self) -> dict[str, int]:
        balances: dict[str, int] = {}
        for block in self.blocks[1:]:
            if block.data.get("type") != "transaction_block":
                continue
            for raw in block.data["transactions"]:
                balances[raw["sender"]] = balances.get(raw["sender"], 0) - raw["amount"]
                balances[raw["recipient"]] = balances.get(raw["recipient"], 0) + raw["amount"]
            reward = block.data["reward"]
            balances[reward["recipient"]] = balances.get(reward["recipient"], 0) + reward["amount"]
        return balances

    def get_balance(self, address: str) -> int:
        """Return confirmed demo coins; pending transfers are not included."""
        if not self._valid_address(address):
            raise ValueError("invalid BCC demo address")
        return self._confirmed_balances().get(address, 0)

    def get_available_balance(self, address: str) -> int:
        """Return confirmed balance minus outgoing transfers waiting in the queue."""
        available = self.get_balance(address)
        for tx in self.pending_transactions:
            if tx.sender == address:
                available -= tx.amount
        return available

    def submit_transaction(self, sender: str, recipient: str, amount: int) -> Transaction:
        """Queue a demo transfer after checking its address and available balance."""
        if not self._valid_address(sender) or not self._valid_address(recipient):
            raise ValueError("sender and recipient must be valid BCC demo addresses")
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("amount must be a positive whole number of demo coins")
        if sender == recipient:
            raise ValueError("sender and recipient must be different")
        if self.get_available_balance(sender) < amount:
            raise ValueError("insufficient confirmed/available demo balance")
        tx = Transaction.create(sender, recipient, amount)
        self.pending_transactions.append(tx)
        return tx

    def mine_pending_transactions(self, miner_address: str, reward: int = DEMO_MINING_REWARD) -> Block:
        """Mine queued transfers and a fixed demo reward into one block."""
        if not self._valid_address(miner_address):
            raise ValueError("miner must be a valid BCC demo address")
        if isinstance(reward, bool) or not isinstance(reward, int) or reward <= 0:
            raise ValueError("reward must be a positive whole number")
        transactions = [tx.to_dict() for tx in self.pending_transactions]
        block = self.mine_block({
            "type": "transaction_block",
            "transactions": transactions,
            "reward": {"recipient": miner_address, "amount": reward},
        })
        self.pending_transactions.clear()
        return block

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

    @staticmethod
    def _validate_transaction_record(raw: Any) -> bool:
        if not isinstance(raw, dict):
            return False
        required = {"sender", "recipient", "amount", "timestamp", "transaction_id"}
        if set(raw) != required:
            return False
        sender, recipient, amount, timestamp = raw["sender"], raw["recipient"], raw["amount"], raw["timestamp"]
        if not Blockchain._valid_address(sender) or not Blockchain._valid_address(recipient):
            return False
        if sender == recipient or isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            return False
        if not isinstance(timestamp, str) or not isinstance(raw["transaction_id"], str):
            return False
        expected = Transaction.calculate_id(sender, recipient, amount, timestamp)
        return raw["transaction_id"] == expected

    def validate(self) -> tuple[bool, str]:
        """Validate proof of work, links and the demo transaction ledger."""
        if not self.blocks:
            return False, "The chain is empty."
        genesis = self.blocks[0]
        if (
            genesis.index != 0
            or genesis.previous_hash != GENESIS_PREVIOUS_HASH
            or genesis.hash != genesis.calculate_hash()
        ):
            return False, "Genesis block is invalid."

        balances: dict[str, int] = {}
        seen_transaction_ids: set[str] = set()
        for position, block in enumerate(self.blocks[1:], start=1):
            previous = self.blocks[position - 1]
            if block.index != position:
                return False, f"Block {position} has an invalid index."
            if block.previous_hash != previous.hash:
                return False, f"Block {position} has an invalid previous-hash link."
            if not block.has_valid_proof():
                return False, f"Block {position} has an invalid hash or proof of work."

            if block.data.get("type") == "transaction_block":
                transactions = block.data.get("transactions")
                reward = block.data.get("reward")
                if not isinstance(transactions, list) or not isinstance(reward, dict):
                    return False, f"Block {position} has malformed transaction data."
                if set(reward) != {"recipient", "amount"}:
                    return False, f"Block {position} has a malformed mining reward."
                if not self._valid_address(reward["recipient"]):
                    return False, f"Block {position} has an invalid reward address."
                if reward["amount"] != DEMO_MINING_REWARD:
                    return False, f"Block {position} has an invalid demo mining reward."
                for raw in transactions:
                    if not self._validate_transaction_record(raw):
                        return False, f"Block {position} contains an invalid transaction."
                    tx_id = raw["transaction_id"]
                    if tx_id in seen_transaction_ids:
                        return False, f"Block {position} contains a duplicate transaction."
                    if balances.get(raw["sender"], 0) < raw["amount"]:
                        return False, f"Block {position} contains an overspending transaction."
                    seen_transaction_ids.add(tx_id)
                    balances[raw["sender"]] = balances.get(raw["sender"], 0) - raw["amount"]
                    balances[raw["recipient"]] = balances.get(raw["recipient"], 0) + raw["amount"]
                balances[reward["recipient"]] = balances.get(reward["recipient"], 0) + reward["amount"]

        return True, "Blockchain is valid."

    def to_dict(self) -> dict[str, Any]:
        return {
            "chain_length": len(self.blocks),
            "difficulty": self.difficulty,
            "valid": self.validate()[0],
            "pending_transactions": [tx.to_dict() for tx in self.pending_transactions],
            "blocks": [block.to_dict() for block in self.blocks],
        }
