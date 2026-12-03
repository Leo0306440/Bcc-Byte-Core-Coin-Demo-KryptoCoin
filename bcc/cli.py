"""Command-line entry point for the local BCC learning application."""
from __future__ import annotations

import argparse
import json

from .blockchain import Blockchain, DEMO_MINING_REWARD


def run_demo() -> int:
    chain = Blockchain(difficulty=3)
    alice = chain.create_wallet()
    bob = chain.create_wallet()
    miner = chain.create_wallet()

    print("BCC – ByteCore Coin | LOCAL EDUCATIONAL DEMO")
    print("No real currency, keys, network or monetary value is involved.\n")
    print("Demo wallet addresses:")
    print(f"  Alice: {alice.address}")
    print(f"  Bob:   {bob.address}")
    print(f"  Miner: {miner.address}")

    print("\nMining the first demo reward ...")
    first = chain.mine_pending_transactions(miner.address)
    print(f"  Block #{first.index}: {first.hash}")
    print(f"  Miner demo balance: {chain.get_balance(miner.address)} BCC")

    print("\nCreating a demo transfer: Miner -> Alice, 12 BCC")
    tx = chain.submit_transaction(miner.address, alice.address, 12)
    print(f"  Transaction ID: {tx.transaction_id}")
    print(f"  Pending transfers: {len(chain.pending_transactions)}")
    print(f"  Miner confirmed balance: {chain.get_balance(miner.address)} BCC")
    print(f"  Miner available balance: {chain.get_available_balance(miner.address)} BCC")

    print("\nMining the transfer and another demo reward ...")
    second = chain.mine_pending_transactions(miner.address)
    print(f"  Block #{second.index}: {second.hash}")
    print(f"  Fixed demo mining reward: {DEMO_MINING_REWARD} BCC")

    print("\nDemo balances (confirmed):")
    print(f"  Alice: {chain.get_balance(alice.address)} BCC")
    print(f"  Bob:   {chain.get_balance(bob.address)} BCC")
    print(f"  Miner: {chain.get_balance(miner.address)} BCC")

    valid, message = chain.validate()
    print(f"\nValidation: {'OK' if valid else 'FAILED'} – {message}")
    print("\nFull local chain:")
    print(json.dumps(chain.to_dict(), indent=2, ensure_ascii=False))
    return 0 if valid else 1


def run_gui() -> int:
    try:
        from .gui import main as gui_main
        return gui_main()
    except ImportError as exc:
        print("Could not start the BCC desktop application.")
        print("Check whether your Python installation includes Tkinter.")
        print(f"Details: {exc}")
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="bcc",
        description="Local educational ByteCore Coin blockchain demo",
    )
    parser.add_argument(
        "command",
        choices=("demo", "gui"),
        help="run the command-line demo or open the desktop application",
    )
    args = parser.parse_args()
    if args.command == "demo":
        return run_demo()
    if args.command == "gui":
        return run_gui()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
