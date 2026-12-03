# Voraussetzungen und Einrichtung / Requirements and Setup

Dieses Dokument erklärt, was du für BCC benötigst, wie du das Projekt herunterlädst, in einem Editor öffnest und startest.

This document explains what you need for BCC, how to download the project, open it in an editor and run it.

---

## Deutsch

### Voraussetzungen

- Windows oder Linux
- Python **3.10 oder neuer**
- Ein Editor bzw. eine Entwicklungsumgebung, die Python ausführen kann. **Visual Studio Code wird empfohlen**, ist aber nicht zwingend erforderlich.
- Für die grafische Oberfläche wird Tkinter benötigt. Es ist bei den meisten Python-Installationen enthalten; auf manchen Linux-Systemen muss das Betriebssystempaket `python3-tk` separat installiert werden. Zusätzliche Python-Pakete benötigt BCC nicht.

### 1. Projekt herunterladen

1. Öffne das [BCC-GitHub-Repository](https://github.com/Leo0306440/Bcc-Byte-Core-Coin-Demo-KryptoCoin).
2. Klicke auf **Code** und anschließend auf **Download ZIP**.
3. Entpacke die heruntergeladene ZIP-Datei, zum Beispiel über **Alle extrahieren…** unter Windows.
4. Merke dir den Speicherort des entpackten Projektordners.

Alternativ kannst du das Repository mit Git oder GitHub Desktop klonen.

### 2. Python installieren

Falls Python noch nicht installiert ist, lade es von [python.org](https://www.python.org/downloads/) herunter und installiere Python 3.10 oder neuer.

Unter Windows kannst du beim Installer die Option zum Hinzufügen von Python zum PATH aktivieren, falls sie angeboten wird.

Prüfe die Installation in einem Terminal:

Windows:
```powershell
py -3 --version
```

Linux:
```bash
python3 --version
```

### 3. Visual Studio Code einrichten (empfohlen)

1. Installiere [Visual Studio Code](https://code.visualstudio.com/).
2. Starte VS Code.
3. Öffne links den Bereich **Extensions / Erweiterungen**.
4. Suche nach **Python** und installiere die Erweiterung von **Microsoft**.
5. Falls VS Code nach einem Python-Interpreter fragt, wähle deine installierte Python-3-Version.

Du kannst stattdessen auch einen anderen Editor oder eine IDE verwenden, sofern du dort ein Terminal öffnen und Python-Befehle ausführen kannst.

### 4. Den richtigen Projektordner öffnen

1. Wähle in VS Code **File → Open Folder… / Datei → Ordner öffnen…**.
2. Wähle den entpackten BCC-Projektordner aus.
3. Bestätige die Auswahl.
4. Kontrolliere im Explorer links, dass die Ordner und Dateien `bcc`, `tests`, `docs` und `pyproject.toml` direkt sichtbar sind.

Die Struktur sollte ungefähr so aussehen:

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

**Wichtig:** Öffne genau den Ordner, in dem `bcc`, `tests` und `pyproject.toml` liegen. Öffne nicht nur den übergeordneten Ordner, den Unterordner `bcc` oder die ZIP-Datei selbst.

### 5. Terminal im Projektordner öffnen

Wähle in VS Code **Terminal → New Terminal / Terminal → Neues Terminal**.

Unter Windows kannst du prüfen, ob du im richtigen Ordner bist:

```powershell
Get-ChildItem
```

In der Ausgabe müssen unter anderem `bcc`, `tests`, `docs` und `pyproject.toml` erscheinen. Falls nicht, öffne über **File → Open Folder…** den richtigen Projektordner und erstelle ein neues Terminal.

### 6. Grafische BCC-Anwendung starten

Windows (PowerShell):
```powershell
py -3 -m bcc.cli gui
```

Linux:
```bash
python3 -m bcc.cli gui
```

**Sprache ändern:** Oben rechts im Programmfenster befindet sich das Auswahlfeld **Sprache / Language**. Wähle dort **Deutsch** oder **English**. Die Oberfläche wird sofort umgestellt. Deine Auswahl wird automatisch gespeichert und beim nächsten Programmstart wiederverwendet. Du musst die Sprache also nicht bei jedem Start erneut auswählen.

Die Anwendung bietet vertikal scrollbar bedienbare Registerkarten, Dashboard, Mining, Demo-Wallets, Transaktionen, Blockchain-Explorer, Ereignisprotokoll und ein Labor. Im Mining kannst du Miner-Wallet, Schwierigkeit, Anzahl der Blöcke pro Auftrag und das Einbeziehen wartender Transaktionen auswählen. Die feste Demo-Belohnung beträgt 50 BCC pro Block. Die Eingabefelder für Schwierigkeit und Blockanzahl sind kontrastreich gestaltet. Standardmäßig läuft automatisches Mining weiter und startet nach jedem gefundenen Block den nächsten Auftrag; deaktiviere die Option für einen einzelnen Mining-Auftrag. Mit „Nach aktuellem Block stoppen“ wird kontrolliert nach dem gerade bearbeiteten Block beendet. Das Aktivitätsprotokoll zeigt zeitlich sortiert Mining-Starts, gefundene Blöcke, Demo-Belohnungen/Auszahlungen und bestätigte bzw. vorgemerkte Transaktionen. Das Monitoring misst Hash-Versuche, Laufzeit und Hashrate für die aktuelle Sitzung. Im Labor kannst du Zielblock, Datenfeld, Nonce, Hash oder Schwierigkeit auswählen und einen Testwert eingeben. Experimente verändern ausschließlich eine temporäre Kopie; die gespeicherte Original-Chain bleibt unverändert. CPU-Mining ist implementiert; GPU- und Pool-Mining sind noch nicht verfügbar. Beim Schließen wird der lokale Demo-Stand gespeichert. Die JSON-Datei liegt im Benutzerverzeichnis unter `.bcc_bytecore_demo/bcc_demo_data.json`.

**Update-Prüfung:** Beim Start prüft BCC im Hintergrund, ob auf GitHub eine neuere Programmversion verfügbar ist. Wenn ja, kannst du den Download und die Installation bestätigen oder ablehnen. Ohne Internet funktioniert BCC weiterhin lokal. Gespeicherte Demo-Blockchain und Wallet-Daten liegen außerhalb des Projektordners und werden vom Update nicht überschrieben. Programmdateien werden vor dem Ersetzen unter `.bcc_bytecore_demo/update_backups/` gesichert. Eigene Änderungen an Programmdateien können durch ein Update ersetzt werden.

**Hinweis zu Linux:** Falls Tkinter fehlt, installiere das passende Systempaket, zum Beispiel `python3-tk` auf Debian/Ubuntu.

### 7. Kommandozeilen-Demo starten

Windows (PowerShell):
```powershell
py -3 -m bcc.cli demo
```

Falls der Befehl `py` nicht verfügbar ist:
```powershell
python -m bcc.cli demo
```

Linux:
```bash
python3 -m bcc.cli demo
```

Die Demo sollte zwei Beispielblöcke minen und unter anderem Hashes, Nonces und das Ergebnis der Blockchain-Prüfung anzeigen.

### 8. Tests ausführen

Windows:
```powershell
py -3 -m unittest discover -s tests -v
```

Alternativ:
```powershell
python -m unittest discover -s tests -v
```

Linux:
```bash
python3 -m unittest discover -s tests -v
```

Die Tests sollten ohne Fehler mit `OK` enden. Führe die Befehle einzeln aus und warte jeweils, bis der vorherige Befehl abgeschlossen ist.

### Fehlerbehebung

**Fehler: `ModuleNotFoundError: No module named 'bcc'`**

Das Terminal befindet sich wahrscheinlich nicht im Projekt-Hauptordner. Prüfe mit `Get-ChildItem`, ob `bcc`, `tests` und `pyproject.toml` sichtbar sind. Falls nicht, öffne in VS Code den entpackten Projektordner, der diese Elemente enthält, und starte ein neues Terminal.

**Fehler: `ImportError: Start directory is not importable: 'tests'`**

Der Ordner `tests` wird vom aktuellen Arbeitsverzeichnis aus nicht gefunden. Öffne den richtigen Projekt-Hauptordner (siehe Abschnitt 4) und wiederhole den Testbefehl.

**Fehler: `py` wird nicht erkannt**

Verwende unter Windows stattdessen `python`. Wenn auch das nicht funktioniert, installiere Python von [python.org](https://www.python.org/downloads/) und starte VS Code anschließend neu.

---

## English

### Requirements

- Windows or Linux
- Python **3.10 or newer**
- An editor or development environment capable of running Python. **Visual Studio Code is recommended**, but not required.
- The graphical interface requires Tkinter. It is included with most Python installations; some Linux distributions require the separate system package `python3-tk`. BCC does not require additional Python packages.

### 1. Download the project

1. Open the [BCC GitHub repository](https://github.com/Leo0306440/Bcc-Byte-Core-Coin-Demo-KryptoCoin).
2. Click **Code**, then select **Download ZIP**.
3. Extract the downloaded ZIP archive (on Windows, use **Extract All**).
4. Remember the location of the extracted project folder.

Alternatively, clone the repository using Git or GitHub Desktop.

### 2. Install Python

If Python is not installed, download Python 3.10 or newer from [python.org](https://www.python.org/downloads/).

On Windows, enable the option to add Python to PATH if the installer offers it.

Check the installation in a terminal:

Windows:
```powershell
py -3 --version
```

Linux:
```bash
python3 --version
```

### 3. Set up Visual Studio Code (recommended)

1. Install [Visual Studio Code](https://code.visualstudio.com/).
2. Start VS Code.
3. Open the **Extensions** view on the left.
4. Search for **Python** and install the extension published by **Microsoft**.
5. If VS Code asks you to select a Python interpreter, choose your installed Python 3 version.

You may use another editor or IDE instead, as long as it allows you to open a terminal and run Python commands.

### 4. Open the correct project folder

1. In VS Code, select **File → Open Folder…**.
2. Select the extracted BCC project folder.
3. Confirm the selection.
4. In the Explorer panel, check that `bcc`, `tests`, `docs` and `pyproject.toml` are visible directly in the project root.

The structure should look similar to this:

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

**Important:** Open the folder that directly contains `bcc`, `tests` and `pyproject.toml`. Do not open only its parent folder, the `bcc` subfolder or the ZIP archive itself.

### 5. Open a terminal in the project folder

In VS Code, select **Terminal → New Terminal**.

On Windows, check that you are in the correct folder:

```powershell
Get-ChildItem
```

The output should include `bcc`, `tests`, `docs` and `pyproject.toml`. If not, use **File → Open Folder…** to open the correct project folder and create a new terminal.

### 6. Start the graphical BCC application

Windows (PowerShell):
```powershell
py -3 -m bcc.cli gui
```

Linux:
```bash
python3 -m bcc.cli gui
```

**Change the language:** At the top right of the application window, use the **Sprache / Language** selector. Choose **Deutsch** or **English**. The interface switches immediately. Your choice is saved automatically and restored the next time you start BCC, so you do not need to select the language again on every launch.

The application includes vertically scrollable tabs, a dashboard, mining, demo wallets, transactions, a blockchain explorer, an event log and a laboratory. Mining settings let you choose the miner wallet, difficulty, number of blocks per job and whether pending transactions are included. The fixed demo reward is 50 BCC per block. The difficulty and block-count inputs use high-contrast styling. Automatic mining is enabled by default and starts the next job after each found block; disable the option to mine a single job. The “Stop after current block” control stops cleanly after the block currently being processed. The activity log lists mining starts, found blocks, demo rewards/payouts, and queued or confirmed transactions in chronological order. Monitoring measures hash attempts, elapsed time and hashrate for the current session. In the laboratory, choose a target block and modify data, nonce, hash or difficulty using your own test value. Experiments modify only a temporary copy; the saved original chain remains unchanged. CPU mining is implemented; GPU and pool mining are not available yet. The local demo state is saved when the application closes. The JSON file is stored in the user home directory under `.bcc_bytecore_demo/bcc_demo_data.json`.

**Linux note:** If Tkinter is missing, install the matching system package, for example `python3-tk` on Debian/Ubuntu.

### 7. Run the command-line demo

Windows (PowerShell):
```powershell
py -3 -m bcc.cli demo
```

If the `py` command is unavailable:
```powershell
python -m bcc.cli demo
```

Linux:
```bash
python3 -m bcc.cli demo
```

The demo should mine two example blocks and display their hashes, nonces and the blockchain validation result.

### 8. Run the tests

Windows:
```powershell
py -3 -m unittest discover -s tests -v
```

Alternative:
```powershell
python -m unittest discover -s tests -v
```

Linux:
```bash
python3 -m unittest discover -s tests -v
```

The tests should finish without errors and report `OK`. Run each command separately and wait for it to finish before entering the next one.

### Troubleshooting

**Error: `ModuleNotFoundError: No module named 'bcc'`**

The terminal is probably not in the project root. Run `Get-ChildItem` and check whether `bcc`, `tests` and `pyproject.toml` are visible. If not, open the extracted project folder containing those items in VS Code and create a new terminal.

**Error: `ImportError: Start directory is not importable: 'tests'`**

The `tests` folder cannot be found from the current working directory. Open the correct project root folder (see section 4) and run the test command again.

**Error: `py` is not recognized**

On Windows, use `python` instead. If that also fails, install Python from [python.org](https://www.python.org/downloads/) and restart VS Code.
