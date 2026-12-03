"""Inspectable transaction records for the local BCC learning project."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json


def _canonical_json(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


@dataclass(frozen=True)
class Transaction:
    sender: str
    recipient: str
    amount: int
    timestamp: str
    transaction_id: str

    @staticmethod
    def calculate_id(sender: str, recipient: str, amount: int, timestamp: str) -> str:
        payload = {
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
            "timestamp": timestamp,
        }
        return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()

    @classmethod
    def create(cls, sender: str, recipient: str, amount: int) -> "Transaction":
        timestamp = datetime.now(timezone.utc).isoformat()
        tx_id = cls.calculate_id(sender, recipient, amount, timestamp)
        return cls(sender, recipient, amount, timestamp, tx_id)

    def to_dict(self) -> dict:
        return {
            "sender": self.sender,
            "recipient": self.recipient,
            "amount": self.amount,
            "timestamp": self.timestamp,
            "transaction_id": self.transaction_id,
        }
