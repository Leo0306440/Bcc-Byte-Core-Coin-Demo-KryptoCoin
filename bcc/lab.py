"""Safe, disposable blockchain experiments for the local BCC learning lab."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from .blockchain import Blockchain


@dataclass
class LabResult:
    experiment: str
    valid: bool
    message: str
    original_valid: bool
    original_unchanged: bool
    chain_copy: Blockchain


def tamper_latest_block(chain: Blockchain, field: str = "data") -> LabResult:
    """Tamper with a deep copy only; the user's real chain is never modified."""
    original_valid = chain.validate()[0]
    original_snapshot = chain.to_dict()
    experiment_chain = deepcopy(chain)
    if len(experiment_chain.blocks) < 2:
        return LabResult(
            "No mined block available", original_valid,
            "Mine at least one block before starting this experiment.",
            original_valid, verify_original_unchanged(original_snapshot, chain), experiment_chain,
        )
    block = experiment_chain.blocks[-1]
    if field == "data":
        block.data["laboratory_tamper"] = "This value was changed in the disposable copy."
    elif field == "nonce":
        block.nonce += 1
    elif field == "hash":
        block.hash = "f" * 64
    else:
        raise ValueError("supported fields are: data, nonce, hash")
    valid, message = experiment_chain.validate()
    return LabResult(
        f"Changed latest block field: {field}", valid, message,
        original_valid, verify_original_unchanged(original_snapshot, chain),
        experiment_chain,
    )


def verify_original_unchanged(before: dict, chain: Blockchain) -> bool:
    """Helper for tests and UI to verify an experiment did not alter the source."""
    return before == chain.to_dict()
