"""Command-line entry point for the first BCC milestone."""

from __future__ import annotations

import argparse
import json

from .blockchain import Blockchain


def run_demo() -> int:
    chain = Blockchain(difficulty=3)

    print("BCC – ByteCore Coin | local blockchain demo")
    print("Mining two demonstration blocks ...")

    first = chain.mine_block(
        {"type": "demo", "note": "First BCC demonstration block"}
    )
    second = chain.mine_block(
        {"type": "demo", "note": "Second BCC demonstration block"}
    )

    print(f"Block #{first.index}: {first.hash} (nonce={first.nonce})")
    print(f"Block #{second.index}: {second.hash} (nonce={second.nonce})")

    valid, message = chain.validate()
    print(f"\nValidation: {'OK' if valid else 'FAILED'} – {message}")
    print("\nFull chain:")
    print(json.dumps(chain.to_dict(), indent=2, ensure_ascii=False))
    return 0 if valid else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="bcc",
        description="Local educational ByteCore Coin blockchain demo",
    )
    parser.add_argument(
        "command",
        choices=("demo",),
        help="run the first local blockchain demonstration",
    )
    args = parser.parse_args()

    if args.command == "demo":
        return run_demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
