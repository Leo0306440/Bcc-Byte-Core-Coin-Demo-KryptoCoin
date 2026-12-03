# BCC development roadmap

## Milestone 1 – Blockchain foundation (implemented)

- [x] Python package structure
- [x] SHA-256 block hashing
- [x] Genesis block
- [x] Previous-hash links
- [x] Proof-of-work nonce search
- [x] Chain validation
- [x] Tampering detection tests
- [x] Windows test run by project owner
- [ ] Linux test run by a Linux tester or CI runner

## Milestone 2 – Local demo transactions and wallets (implemented prototype)

- [x] Random demo wallet addresses (no private keys or seed phrases)
- [x] Transaction data model and transaction identifiers
- [x] Pending transaction queue
- [x] Whole-number transfer validation
- [x] Confirmed and available demo balances
- [x] Fixed 50 BCC demonstration mining reward
- [x] Ledger validation and overspending checks
- [x] Persistent local JSON storage for wallets, chain and pending transfers
- [ ] Optional educational signature experiment, clearly marked insecure and separate from normal demo transfers

## Milestone 3 – Mining

- [ ] CPU reference miner with measurable hash rate
- [ ] Mining job and result interfaces
- [ ] GPU backend selection and hardware compatibility tests
- [ ] CPU/GPU result parity tests

## Milestone 4 – Mining pool

- [ ] Local pool service
- [ ] Share validation
- [ ] Multiple miners on one computer
- [ ] Multiple miners over a local network
- [ ] Demo payout threshold and transparent accounting

## Milestone 5 – Nodes and persistence

- [ ] SQLite storage
- [ ] Local node API
- [ ] Node discovery/configuration
- [ ] Chain synchronization
- [ ] Fork detection and demonstration

## Milestone 6 – First desktop application (implemented prototype)

- [x] Tkinter desktop window
- [x] Overview dashboard
- [x] Demo wallet management
- [x] Queue demo transfers
- [x] Trigger local demo mining and rewards
- [x] Blockchain explorer with block details
- [x] Local JSON save/load
- [x] CPU mining session statistics (hash attempts, elapsed time, estimated hashrate)
- [ ] Pool statistics
- [ ] System telemetry with permission
- [x] Session event log
- [ ] Exportable demo data

## Milestone 7 – Laboratory

- [x] Tamper with a disposable block copy (data, nonce, stored hash)
- [x] Verify that the original saved chain remains unchanged
- [ ] Tamper with transaction fields
- [ ] Change transaction fields
- [ ] Recalculate hashes and compare validation
- [ ] Difficulty experiments
- [ ] Invalid share injection
- [ ] Pause/stop local miners
- [ ] Simulated network partitions
- [ ] Fork and chain selection experiments
- [ ] Reset and replay experiments

## Milestone 8 – Documentation and release

- [ ] Windows setup guide
- [ ] Linux setup guide
- [ ] User guide
- [ ] Mining and pool guide
- [ ] Troubleshooting
- [ ] Automated tests on Windows and Linux
- [ ] Video presentation assets kept separate from user setup docs

## Platform testing policy

The project owner currently tests on Windows. Linux support will be developed and documented, but Linux instructions must be labeled unverified until tested on Linux or by an automated Linux CI runner.
