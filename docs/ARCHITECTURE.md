# BCC architecture – initial milestone

## Design principles

1. **Local-first:** the first version runs entirely on one computer.
2. **Inspectable:** block fields, hashes, nonce values and validation results are visible.
3. **Educational, not financial:** BCC coins and data have no monetary value.
4. **One consensus rule:** CPU and future GPU miners must search for proofs that the same validator accepts.
5. **Safe experiments:** destructive laboratory actions use disposable copies or explicitly resettable test chains.

## Current blockchain core

The current core stores blocks in memory. Each block contains a sequential index, UTC timestamp, demonstration data, previous block hash, proof-of-work difficulty, nonce and SHA-256 hash.

The hash is calculated from a canonical JSON representation of all block fields except the stored hash. Canonical serialization sorts object keys and removes unnecessary whitespace so the same data produces the same digest.

Proof of work succeeds when the calculated SHA-256 hash begins with the configured number of zero hexadecimal characters. Increasing difficulty makes finding a matching nonce harder on average. The genesis block is a fixed starting point and does not require mining.

## Planned components

- Transactions: demo transactions, validation and pending transaction queue
- Wallet: generated demo identities and signing experiments; never real-wallet compatibility
- CPU miner: readable reference implementation
- GPU miner: accelerated implementation using a portable compute backend selected after hardware tests
- Mining pool: local pool server, shares and demo payout accounting
- Network: local nodes and chain synchronization
- Dashboard: local web UI and explorer
- Laboratory: controlled tampering, forks, network interruptions and load experiments
- Database: persistent local chain and experiment records

## Important consensus rule

Mining implementations may differ, but the block format, hash serialization and validation rule must remain identical. The validator is authoritative; a miner cannot make an invalid block valid by reporting a successful share.

## Current limitations

The current chain is in-memory, single-node and intentionally minimal. It has no transaction signatures, persistent storage, peer-to-peer protocol, wallet security, pool protocol or GPU backend. It must not be used as a real cryptocurrency.
