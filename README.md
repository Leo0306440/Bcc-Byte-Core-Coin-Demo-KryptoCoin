# BCC – ByteCore Coin

**BCC is an educational, local-only blockchain and mining laboratory.** Its coins have no monetary value and cannot be exchanged for real cryptocurrency.

The project explains blockchains, transactions, proof of work, mining pools and nodes through a working demonstration.

> **Status:** Early development. This is the first blockchain-core milestone. It is not a real cryptocurrency, is not production-secure and must not store value or secrets.

## Goals

- Windows and Linux support
- Local demonstration network on one computer and over a local network
- Transparent blockchain data and inspectable proof of work
- CPU and GPU mining planned; CPU reference implementation comes first
- Pool mining with multiple local/LAN miners
- Web dashboard and blockchain explorer
- A laboratory for safely changing demo data and observing validation failures

## Current milestone

Implemented: SHA-256 block hashes, linked blocks, configurable proof of work, mining, chain validation and a command-line demo.

Not implemented yet: GPU mining, wallets, transactions, pool service, networking, dashboard and laboratory UI.

## Requirements

Python 3.10 or newer. The blockchain core currently uses only the Python standard library.

## Run on Windows

PowerShell in the repository folder:

```powershell
py -3 -m bcc.cli demo
```

If the py launcher is unavailable, use `python -m bcc.cli demo`.

## Run on Linux

Terminal in the repository folder:

```bash
python3 -m bcc.cli demo
```

## Run tests

Windows: `py -3 -m unittest discover -s tests -v`

Linux: `python3 -m unittest discover -s tests -v`

## Project structure

- `bcc/` – blockchain core and command-line demo
- `tests/` – automated tests
- `docs/` – architecture and roadmap

## Safety and demonstration scope

BCC is deliberately isolated from real cryptocurrency networks. Its addresses, balances and coins are demonstration data only. Do not enter real wallet seed phrases, private keys or credentials. Laboratory manipulation will operate on disposable local test data and clearly label simulated results.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Development roadmap](docs/ROADMAP.md)

## License

No license has been selected yet. Until one is added, normal copyright applies; do not assume unrestricted reuse.
