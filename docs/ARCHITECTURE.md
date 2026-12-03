# BCC architecture – local educational prototype

## Design principles

1. **Local-first:** the current version runs entirely on one computer and keeps its chain in memory.
2. **Inspectable:** block fields, hashes, nonce values, transactions and validation results are visible.
3. **Educational, not financial:** BCC coins and data have no monetary value.
4. **No real wallets:** wallet addresses are random demo identifiers. There are no private keys, seed phrases, signatures, or compatibility with real cryptocurrency wallets.
5. **One consensus rule:** CPU and future GPU miners must search for proofs that the same validator accepts.
6. **Safe experiments:** destructive laboratory actions will use disposable copies or explicitly resettable test chains.

## Current blockchain core

The current core stores blocks in memory. Each block contains a sequential index, UTC timestamp, demonstration data, previous block hash, proof-of-work difficulty, nonce and SHA-256 hash.

The hash is calculated from a canonical JSON representation of all block fields except the stored hash. Canonical serialization sorts object keys and removes unnecessary whitespace so the same data produces the same digest.

Proof of work succeeds when the calculated SHA-256 hash begins with the configured number of zero hexadecimal characters. Increasing difficulty makes finding a matching nonce harder on average. The genesis block is a fixed starting point and does not require mining.

## Implemented demo economy

- Wallet creation generates a random address in the form `BCC-...`; it does not generate a key pair or secret.
- Transactions contain sender, recipient, whole-number amount, timestamp and a SHA-256 transaction identifier.
- Transfers are queued as pending and do not change confirmed balances until mined.
- A transaction block contains the queued transfers and a fixed reward of 50 demo BCC for its miner.
- Balances are calculated by replaying the transaction blocks; they are not stored as authoritative wallet files.
- Validation checks transaction identifiers, addresses, positive amounts, duplicate transactions, available funds and the fixed mining reward.

This is intentionally simplified. There are no cryptographic signatures, transaction fees, mempool networking, persistence, or protection against a malicious local process. The transaction ID is a checksum-like identifier, not proof of authorization.

## Planned components

- CPU miner: readable reference implementation with measurable hash rate
- GPU miner: accelerated implementation using a portable compute backend selected after hardware tests
- Mining pool: local pool server, shares and demo payout accounting
- Network: local nodes and chain synchronization
- Dashboard: local web UI and explorer
- Laboratory: controlled tampering, forks, network interruptions and load experiments
- Database: persistent local chain and experiment records

## Important consensus rule

Mining implementations may differ, but the block format, hash serialization and validation rule must remain identical. The validator is authoritative; a miner cannot make an invalid block valid by reporting a successful share.

## Current limitations

The current chain is in-memory, single-node and intentionally minimal. It has no transaction signatures, persistent storage, peer-to-peer protocol, pool protocol, or GPU backend. It is not a real cryptocurrency and must not be used to store value or secrets.
