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

- Python 3.10 or newer
- Visual Studio Code (recommended editor; optional, but the steps below use it)
- GitHub account is not required to download the ZIP archive

The blockchain core currently uses only the Python standard library. No extra Python packages are needed for this first demo.

## 1. Download the project

1. Open the [BCC GitHub repository](https://github.com/Leo0306440/Bcc-Byte-Core-Coin-Demo-KryptoCoin).
2. Click the green **Code** button.
3. Choose **Download ZIP**.
4. Open your Windows Downloads folder.
5. Right-click the downloaded ZIP file and choose **Alle extrahieren…** (Extract All).
6. Remember where you extracted the folder. You should end up with a project folder named similar to `Bcc-Byte-Core-Coin-Demo-KryptoCoin`.

**Important:** Do not open the ZIP file directly in VS Code. Extract it first.

## 2. Install and prepare Visual Studio Code

1. Download Visual Studio Code from the [official website](https://code.visualstudio.com/).
2. Run the installer and complete the installation with the normal recommended settings.
3. Start Visual Studio Code.
4. Open the Extensions view on the left (the four-square icon), search for **Python**, and install the extension published by **Microsoft**.
5. If VS Code asks you to select a Python interpreter, choose your installed Python 3 version.

Python itself must be installed separately from VS Code. If Python is not installed, download it from [python.org](https://www.python.org/downloads/). On Windows, enable the option to add Python to PATH if the installer offers it.

## 3. Open the correct project folder in VS Code

1. In VS Code, choose **File → Open Folder…**.
2. Select the extracted folder `Bcc-Byte-Core-Coin-Demo-KryptoCoin`.
3. Confirm **Select Folder**.
4. In the Explorer panel on the left, check that you can see these items directly at the top level:

```text
Bcc-Byte-Core-Coin-Demo-KryptoCoin/
├── bcc/
│   ├── __init__.py
│   ├── blockchain.py
│   └── cli.py
├── docs/
├── tests/
├── pyproject.toml
└── README.md
```

**Important:** Open the folder that contains `bcc`, `tests` and `pyproject.toml` directly. Do not open only the parent folder, the `bcc` subfolder, or the ZIP archive.

## 4. Open the VS Code terminal

1. In VS Code, choose **Terminal → New Terminal**.
2. A PowerShell terminal should appear at the bottom.
3. The path shown before the `>` should end with the extracted project folder name.
4. To check the folder contents, enter:

```powershell
Get-ChildItem
```

You should see `bcc`, `tests`, `docs`, `README.md` and `pyproject.toml`.

If you do not see those names, the terminal is in the wrong folder. In VS Code choose **File → Open Folder…** again and select the correct extracted project folder.

## 5. Start the BCC demonstration on Windows

Run this command in the VS Code terminal:

```powershell
py -3 -m bcc.cli demo
```

If Windows does not recognize `py`, try:

```powershell
python -m bcc.cli demo
```

The program should mine two example blocks and print their hashes, nonces and the chain validation result.

## 6. Run the tests on Windows

Run this as a separate command:

```powershell
py -3 -m unittest discover -s tests -v
```

If you use `python` instead of `py -3`, run:

```powershell
python -m unittest discover -s tests -v
```

The tests should finish with `OK`. Run the commands one at a time; wait for the first command to finish before entering the next one.

## 7. Run on Linux

Python 3.10 or newer is required. Open a terminal in the extracted/cloned repository folder.

Start the demo:

```bash
python3 -m bcc.cli demo
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

Linux instructions are documented, but this early milestone has not yet been independently tested on Linux.

## Troubleshooting

### `ModuleNotFoundError: No module named 'bcc'`

The terminal is almost certainly not in the project root folder, or the project was not extracted correctly.

1. In the VS Code terminal, run `Get-ChildItem` (Windows PowerShell).
2. Check that `bcc`, `tests` and `pyproject.toml` appear in the output.
3. If they do not appear, use **File → Open Folder…** and open the extracted project folder that contains those items.
4. Open a new terminal and try the demo command again.

### `ImportError: Start directory is not importable: 'tests'`

This usually means the terminal is not in the project root or the `tests` folder is missing. Check the folder structure in section 3 and open the correct folder.

### `py` is not recognized

Try the same command with `python` instead of `py -3`. If that also fails, install Python from [python.org](https://www.python.org/downloads/) and restart VS Code.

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
