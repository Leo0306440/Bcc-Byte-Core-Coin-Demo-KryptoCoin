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
    experiment_chain = deepcopy(chain)
    if len(experiment_chain.blocks) < 2:
        return LabResult(
            "No mined block available", original_valid,
            "Mine at least one block before starting this experiment.",
            original_valid, chain.to_dict() == experiment_chain.to_dict(), experiment_chain,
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
        original_valid, chain.to_dict() == _chain_without_pending_difference(experiment_chain, chain),
        experiment_chain,
    )


def _chain_without_pending_difference(copy_chain: Blockchain, original: Blockchain) -> bool:
    # Compare only the actual source chain; pending queue and all blocks must match.
    return copy_chain.to_dict() == original.to_dict()


def verify_original_unchanged(before: dict, chain: Blockchain) -> bool:
    """Helper for tests and UI to verify an experiment did not alter the source."""
    return before == chain.to_dict()
