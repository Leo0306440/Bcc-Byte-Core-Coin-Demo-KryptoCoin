"""Bilingual, scrollable desktop UI for the local BCC learning project."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from .blockchain import Blockchain, DEMO_MINING_REWARD, MAX_DIFFICULTY
from .storage import load_state, save_state
from .wallet import Wallet
from .updater import check_for_update, install_update

APP_TITLE = "BCC – ByteCore Coin | Local Learning Lab"
DATA_DIR = Path.home() / ".bcc_bytecore_demo"
SAVE_PATH = DATA_DIR / "bcc_demo_data.json"
SETTINGS_PATH = DATA_DIR / "settings.json"

BG = "#0b1220"
PANEL = "#121e30"
PANEL_ALT = "#18263a"
BORDER = "#263a52"
TEXT = "#e6eef8"
MUTED = "#91a4ba"
ACCENT = "#38bdf8"
GREEN = "#34d399"
RED = "#fb7185"

TEXTS = {
"de": {
"language":"Sprache", "dashboard":"Übersicht", "mining":"Mining", "wallets":"Wallets",
"transactions":"Transaktionen", "explorer":"Blockchain-Explorer", "lab":"Labor / Experimente",
"events":"Ereignisprotokoll", "offline":"LOKALES LERNPROJEKT · KEIN ECHTES GELD",
"save":"Lokal speichern", "ready":"Bereit · Lokaler Demo-Modus", "blocks":"Blöcke",
"wallet_count":"Demo-Wallets", "pending":"Offene Transaktionen", "difficulty":"Schwierigkeit",
"overview_title":"Netzwerkübersicht", "overview_sub":"Live-Übersicht deiner lokalen Demonstrations-Blockchain.",
"mining_snapshot":"Mining-Übersicht", "hashrate":"Hashrate", "hashes":"Hash-Versuche",
"last_time":"Letzte Mining-Zeit", "last_hash":"Letzter Block-Hash", "integrity":"Blockchain-Integrität",
"valid":"GÜLTIG", "invalid":"UNGÜLTIG", "quick":"Schnellzugriff", "create_wallet":"Demo-Wallet erstellen",
"open_mining":"Mining öffnen", "open_lab":"Labor öffnen", "mining_title":"Mining-Zentrale",
"mining_sub":"CPU-Referenz-Mining auf diesem Computer. GPU- und Pool-Mining sind noch nicht implementiert.",
"session_rate":"Hashrate (Sitzung)", "attempt_count":"Hash-Versuche", "mined_blocks":"Geminte Blöcke",
"elapsed":"Mining-Zeit", "job_settings":"Mining-Auftrag konfigurieren", "miner":"Miner-Wallet",
"diff":"Schwierigkeit (führende Nullen)", "block_count":"Anzahl Blöcke pro Auftrag",
"include_pending":"Offene Transaktionen in den nächsten Block aufnehmen",
"reward_info":"Feste Demo-Belohnung pro Block: 50 BCC (nicht veränderbar)",
"start_mining":"Mining starten", "stop_mining":"Nach aktuellem Block stoppen",
"mining_idle":"Bereit für einen Mining-Auftrag.", "mining_running":"Mining läuft …",
"mining_done":"Mining-Auftrag abgeschlossen.", "mining_stopped":"Mining nach aktuellem Block gestoppt.",
"wallet_title":"Demo-Wallet-Verzeichnis", "address":"Demo-Adresse", "confirmed":"Bestätigt (BCC)",
"available":"Verfügbar (BCC)", "wallet_note":"Zufällige Demo-Kennungen. Keine privaten Schlüssel oder Seed-Phrasen.",
"tx_title":"Transaktionswerkstatt", "tx_sub":"Transaktion vormerken und anschließend durch Mining bestätigen.",
"sender":"Absender", "recipient":"Empfänger", "amount":"Betrag (ganze BCC)",
"queue_tx":"Transaktion vormerken", "pending_title":"Wartende Transaktionen",
"tx_note":"Vorgemerkte Transfers ändern bestätigte Kontostände erst nach dem Mining.",
"block":"Block", "nonce":"Nonce", "hash":"SHA-256-Hash", "block_details":"Ausgewählter Block · JSON-Daten",
"explorer_title":"Blockchain-Explorer", "explorer_sub":"Untersuche Blöcke, Proof of Work und Transaktionsdaten.",
"lab_title":"Blockchain-Labor", "lab_sub":"Experimente laufen ausschließlich auf einer temporären Kopie. Die Original-Blockchain bleibt unverändert.",
"sandbox":"SICHERE TESTUMGEBUNG", "sandbox_note":"Alle Änderungen betreffen nur die Experiment-Kopie. Die gespeicherte Chain wird nicht verändert.",
"lab_settings":"Experiment konfigurieren", "target_block":"Zielblock", "field":"Zu veränderndes Feld",
"new_value":"Neuer Wert", "run_experiment":"Experiment ausführen", "reset_lab":"Kopie zurücksetzen",
"lab_result":"Ergebnis und Erklärung", "lab_none":"Noch kein Experiment ausgeführt.",
"lab_hint":"Für Daten/Text einen beliebigen Text eingeben. Für Nonce oder Schwierigkeit eine Zahl. Für Hash einen beliebigen Text.",
"events_title":"Ereignisprotokoll", "events_sub":"Aktionen dieser lokalen Anwendungssitzung.",
"clear":"Protokoll leeren", "saved":"Lokaler Demo-Stand gespeichert.", "save_failed":"Speichern fehlgeschlagen",
"wallet_required":"Erstelle zuerst eine Demo-Wallet und wähle sie als Miner aus.",
"mining_busy":"Während des Minings sind Änderungen an Wallets und Transaktionen gesperrt.",
"mining_started":"Mining gestartet", "mining_error":"Mining-Fehler", "tx_error":"Transaktion abgelehnt",
"lab_need_block":"Mine zuerst mindestens einen Block, damit es einen Experimentierblock gibt.",
"lab_original":"Original unverändert", "yes":"JA", "no":"NEIN", "experiment_valid":"Experiment-Kopie ist weiterhin gültig.",
"experiment_invalid":"Experiment-Kopie ist ungültig (wie erwartet).", "copy_discarded":"Experiment-Kopie verworfen.",
"chain_valid":"Blockchain ist gültig.", "chain_invalid":"Blockchain ist ungültig.",
"close_mining":"Mining läuft noch. Warte, bis der aktuelle Block fertig ist.",
"amount_error":"Der Betrag muss eine positive ganze Zahl sein.",
"unknown":"Unbekannt", "last_result":"Letztes Ergebnis", "cpu_only":"Nur lokale CPU-Referenzimplementierung. Keine Verbindung zu einem echten Netzwerk.",
"update_check":"Suche nach BCC-Updates auf GitHub …", "update_available":"Eine neue BCC-Version ({version}) ist verfügbar. Jetzt herunterladen und installieren? Deine lokalen Demo-Daten bleiben erhalten. Eigene Änderungen an Programmdateien können überschrieben werden.",
"update_none":"BCC ist aktuell.", "update_done":"Update heruntergeladen. Bitte BCC schließen und erneut starten.",
"update_error":"Update konnte nicht installiert werden: {error}",
},
"en": {
"language":"Language", "dashboard":"Dashboard", "mining":"Mining", "wallets":"Wallets",
"transactions":"Transactions", "explorer":"Blockchain Explorer", "lab":"Lab / Experiments",
"events":"Event Log", "offline":"LOCAL LEARNING PROJECT · NO REAL MONEY",
"save":"Save locally", "ready":"Ready · Local demo mode", "blocks":"Blocks",
"wallet_count":"Demo wallets", "pending":"Pending transactions", "difficulty":"Difficulty",
"overview_title":"Network overview", "overview_sub":"Live overview of your local demonstration blockchain.",
"mining_snapshot":"Mining overview", "hashrate":"Hashrate", "hashes":"Hash attempts",
"last_time":"Last mining time", "last_hash":"Last block hash", "integrity":"Blockchain integrity",
"valid":"VALID", "invalid":"INVALID", "quick":"Quick actions", "create_wallet":"Create demo wallet",
"open_mining":"Open mining", "open_lab":"Open laboratory", "mining_title":"Mining control center",
"mining_sub":"CPU reference mining on this computer. GPU and pool mining are not implemented yet.",
"session_rate":"Session hashrate", "attempt_count":"Hash attempts", "mined_blocks":"Blocks mined",
"elapsed":"Mining time", "job_settings":"Configure mining job", "miner":"Miner wallet",
"diff":"Difficulty (leading zeroes)", "block_count":"Blocks per job",
"include_pending":"Include pending transactions in the next block",
"reward_info":"Fixed demo reward per block: 50 BCC (cannot be changed)",
"start_mining":"Start mining", "stop_mining":"Stop after current block",
"mining_idle":"Ready for a mining job.", "mining_running":"Mining in progress …",
"mining_done":"Mining job completed.", "mining_stopped":"Mining stopped after the current block.",
"wallet_title":"Demo wallet directory", "address":"Demo address", "confirmed":"Confirmed (BCC)",
"available":"Available (BCC)", "wallet_note":"Random demo identifiers. No private keys or seed phrases.",
"tx_title":"Transaction workshop", "tx_sub":"Queue a transfer and then mine a block to confirm it.",
"sender":"Sender", "recipient":"Recipient", "amount":"Amount (whole BCC)",
"queue_tx":"Queue transaction", "pending_title":"Pending transactions",
"tx_note":"Queued transfers change confirmed balances only after mining.",
"block":"Block", "nonce":"Nonce", "hash":"SHA-256 hash", "block_details":"Selected block · JSON data",
"explorer_title":"Blockchain explorer", "explorer_sub":"Inspect blocks, proof of work and transaction data.",
"lab_title":"Blockchain laboratory", "lab_sub":"Experiments run only on a temporary copy. Your original blockchain remains unchanged.",
"sandbox":"SAFE TEST ENVIRONMENT", "sandbox_note":"All changes affect only the experiment copy. The saved chain is never modified.",
"lab_settings":"Configure experiment", "target_block":"Target block", "field":"Field to modify",
"new_value":"New value", "run_experiment":"Run experiment", "reset_lab":"Reset copy",
"lab_result":"Result and explanation", "lab_none":"No experiment has been run yet.",
"lab_hint":"Enter any text for data/text. Enter a number for nonce or difficulty. Enter any text for hash.",
"events_title":"Event log", "events_sub":"Actions performed during this local application session.",
"clear":"Clear log", "saved":"Local demo state saved.", "save_failed":"Save failed",
"wallet_required":"Create a demo wallet first and select it as miner.",
"mining_busy":"Wallet and transaction changes are disabled while mining.",
"mining_started":"Mining started", "mining_error":"Mining error", "tx_error":"Transaction rejected",
"lab_need_block":"Mine at least one block before starting an experiment.",
"lab_original":"Original unchanged", "yes":"YES", "no":"NO", "experiment_valid":"Experiment copy is still valid.",
"experiment_invalid":"Experiment copy is invalid (as expected).", "copy_discarded":"Experiment copy discarded.",
"chain_valid":"Blockchain is valid.", "chain_invalid":"Blockchain is invalid.",
"close_mining":"Mining is still running. Wait until the current block finishes.",
"amount_error":"Amount must be a positive whole number.",
"unknown":"Unknown", "last_result":"Last result", "cpu_only":"Local CPU reference implementation only. No connection to a real network.",
"update_check":"Checking GitHub for BCC updates …", "update_available":"A new BCC version ({version}) is available. Download and install it now? Your local demo data will be preserved. Custom changes to program files may be overwritten.",
"update_none":"BCC is up to date.", "update_done":"Update downloaded. Please close BCC and start it again.",
"update_error":"Could not install update: {error}",
}
}


class ScrollablePage(ttk.Frame):
    """A tab page with its own vertical scrollbar and mouse-wheel support."""
    def __init__(self, parent, app):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, borderwidth=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, padding=18)
        self.window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.inner.bind("<Configure>", self._update_region)
        self.canvas.bind("<Configure>", self._resize_inner)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)
        self.app = app

    def _update_region(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_inner(self, event):
        self.canvas.itemconfigure(self.window_id, width=event.width)

    def _bind_wheel(self, _event=None):
        self.canvas.bind_all("<MouseWheel>", self._wheel)
        self.canvas.bind_all("<Button-4>", self._wheel_linux)
        self.canvas.bind_all("<Button-5>", self._wheel_linux)

    def _unbind_wheel(self, _event=None):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _wheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _wheel_linux(self, event):
        self.canvas.yview_scroll(-1 if event.num == 4 else 1, "units")


class BCCApplication(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1420x900")
        self.minsize(1000, 680)
        self.configure(bg=BG)
        self.chain = Blockchain(difficulty=3)
        self.wallets: list[Wallet] = []
        self.lang = self._load_language()
        self.mining_stats = {"blocks": 0, "attempts": 0, "seconds": 0.0, "last_seconds": 0.0, "last_hash": "—"}
        self.mining_active = False
        self.stop_event = threading.Event()
        self.event_messages: list[str] = []
        self.lab_chain: Blockchain | None = None
        self._load_existing_state()
        self._configure_style()
        self._build_ui()
        self.refresh_all()
        self.log_event("BCC desktop application started in local demo mode")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(1400, self._start_update_check)

    def _start_update_check(self) -> None:
        """Check GitHub in the background; BCC remains usable without internet."""
        def worker():
            try:
                update = check_for_update()
                self.after(0, self._show_update_result, update, None)
            except Exception as exc:
                self.after(0, self._show_update_result, None, str(exc))

        threading.Thread(target=worker, name="BCC-Update-Check", daemon=True).start()

    def _show_update_result(self, update, error) -> None:
        if error or update is None:
            return  # Offline or GitHub unavailable: never block local use.
        if not update.get("available"):
            return
        version = update["version"]
        prompt = self.t("update_available").format(version=version)
        if not messagebox.askyesno("BCC Update", prompt):
            return
        self.status_var.set(self.t("update_check"))

        def worker():
            try:
                install_update()
                self.after(0, self._update_installed)
            except Exception as exc:
                self.after(0, lambda err=str(exc): messagebox.showerror(
                    "BCC Update", self.t("update_error").format(error=err)
                ))

        threading.Thread(target=worker, name="BCC-Update-Installer", daemon=True).start()

    def _update_installed(self) -> None:
        messagebox.showinfo("BCC Update", self.t("update_done"))
        self.status_var.set(self.t("update_done"))

    def t(self, key: str) -> str:
        return TEXTS[self.lang].get(key, key)

    def _load_language(self) -> str:
        try:
            data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            return data.get("language", "de") if data.get("language") in ("de", "en") else "de"
        except (OSError, ValueError, TypeError):
            return "de"

    def _save_language(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(json.dumps({"language": self.lang}, indent=2), encoding="utf-8")

    def _load_existing_state(self) -> None:
        if SAVE_PATH.exists():
            try:
                self.chain, self.wallets = load_state(SAVE_PATH)
            except Exception as exc:
                messagebox.showwarning("BCC", f"Saved demo data could not be loaded:\n{exc}")

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=TEXT)
        style.configure("Muted.TLabel", foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground=TEXT)
        style.configure("Section.TLabel", font=("Segoe UI", 14, "bold"), foreground=ACCENT)
        style.configure("TLabelFrame", background=PANEL, foreground=ACCENT, bordercolor=BORDER, relief="solid")
        style.configure("TLabelFrame.Label", background=PANEL, foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.configure("TButton", background=PANEL_ALT, foreground=TEXT, bordercolor=BORDER, padding=(12, 8), font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#24415e"), ("disabled", "#1a2636")], foreground=[("disabled", MUTED)])
        style.configure("Accent.TButton", background="#075985", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#0369a1")])
        style.configure("TEntry", fieldbackground="#f8fafc", foreground="#0b1220", insertcolor="#0b1220", bordercolor=BORDER)
        style.map("TEntry", fieldbackground=[("disabled", "#dbe4ee"), ("readonly", "#e2e8f0")], foreground=[("disabled", "#334155")])
        style.configure("TSpinbox", fieldbackground="#f8fafc", foreground="#0b1220", insertcolor="#0b1220", arrowcolor="#0b1220", bordercolor=BORDER)
        style.map("TSpinbox", fieldbackground=[("readonly", "#f8fafc"), ("disabled", "#dbe4ee")], foreground=[("readonly", "#0b1220"), ("disabled", "#334155")])
        style.configure("TCombobox", fieldbackground=PANEL_ALT, background=PANEL_ALT, foreground=TEXT, arrowcolor=TEXT)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL_ALT)], foreground=[("readonly", TEXT)])
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(2, 4, 2, 0))
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=MUTED, padding=(13, 9), bordercolor=BORDER)
        style.map("TNotebook.Tab", background=[("selected", "#075985"), ("active", "#1e3a56")], foreground=[("selected", "#ffffff"), ("active", TEXT)])
        style.configure("Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT, foreground=TEXT, rowheight=29, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=PANEL, foreground=ACCENT, padding=7, font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#075985")], foreground=[("selected", "#ffffff")])
        style.configure("TProgressbar", troughcolor=PANEL_ALT, background=ACCENT, bordercolor=BORDER)

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=22, pady=(14, 10))
        title_area = tk.Frame(header, bg=BG)
        title_area.pack(side="left", fill="x", expand=True)
        tk.Label(title_area, text="BYTECORE COIN", bg=BG, fg=ACCENT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(title_area, text="Local Learning Lab", bg=BG, fg=TEXT, font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(title_area, text=self.t("offline"), bg=BG, fg=GREEN, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(3, 0))
        language_area = tk.Frame(header, bg=BG)
        language_area.pack(side="right", anchor="n")
        tk.Label(language_area, text=self.t("language"), bg=BG, fg=MUTED).pack(side="left", padx=(0, 8))
        self.language_var = tk.StringVar(value="Deutsch" if self.lang == "de" else "English")
        self.language_combo = ttk.Combobox(language_area, textvariable=self.language_var, values=("Deutsch", "English"), state="readonly", width=12)
        self.language_combo.pack(side="left")
        self.language_combo.bind("<<ComboboxSelected>>", self.change_language)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(0, 8))
        self.pages: dict[str, ScrollablePage] = {}
        self.tabs: dict[str, ttk.Frame] = {}
        tab_defs = (("dashboard", "dashboard"), ("mining", "mining"), ("wallets", "wallets"),
                    ("transactions", "transactions"), ("explorer", "explorer"), ("lab", "lab"), ("events", "events"))
        for key, label_key in tab_defs:
            page = ScrollablePage(self.notebook, self)
            self.pages[key] = page
            self.tabs[key] = page.inner
            self.notebook.add(page, text=self.t(label_key))
        self._build_dashboard()
        self._build_mining()
        self._build_wallets()
        self._build_transactions()
        self._build_explorer()
        self._build_lab()
        self._build_events()

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=20, pady=(0, 10))
        self.status_var = tk.StringVar(value=self.t("ready"))
        tk.Label(footer, textvariable=self.status_var, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)
        ttk.Button(footer, text=self.t("save"), command=self.save_now).pack(side="right")

    def change_language(self, _event=None) -> None:
        self.lang = "de" if self.language_var.get() == "Deutsch" else "en"
        try:
            self._save_language()
        except OSError as exc:
            messagebox.showwarning("BCC", str(exc))
        selected = self.notebook.index(self.notebook.select())
        for child in self.winfo_children():
            if child is not self.notebook:
                child.destroy()
        self.notebook.destroy()
        self._build_ui()
        self.notebook.select(min(selected, len(self.notebook.tabs()) - 1))
        self.refresh_all()
        self.status_var.set(self.t("ready"))

    def _heading(self, parent, title, subtitle=""):
        ttk.Label(parent, text=title, style="Title.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(parent, text=subtitle, style="Muted.TLabel", wraplength=1120).pack(anchor="w", pady=(3, 14))

    def _metric(self, parent, label, var):
        card = ttk.Frame(parent, style="Panel.TFrame", padding=14)
        card.pack(side="left", fill="both", expand=True, padx=(0, 9))
        tk.Label(card, text=label.upper(), bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(card, textvariable=var, bg=PANEL, fg=ACCENT, font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(7, 0))

    def _build_dashboard(self):
        tab = self.tabs["dashboard"]
        self._heading(tab, self.t("overview_title"), self.t("overview_sub"))
        self.metric_vars = {}
        row = ttk.Frame(tab); row.pack(fill="x", pady=(3, 16))
        for key in ("blocks", "wallet_count", "pending", "difficulty"):
            self.metric_vars[key] = tk.StringVar(value="0")
            self._metric(row, self.t(key), self.metric_vars[key])
        lower = ttk.Frame(tab); lower.pack(fill="both", expand=True)
        box = ttk.LabelFrame(lower, text=self.t("mining_snapshot"), padding=14)
        box.pack(side="left", fill="both", expand=True, padx=(0, 9))
        self.dash_vars = {k: tk.StringVar(value="—") for k in ("rate", "attempts", "time", "hash")}
        for label, key in ((self.t("hashrate"), "rate"), (self.t("hashes"), "attempts"),
                           (self.t("last_time"), "time"), (self.t("last_hash"), "hash")):
            tk.Label(box, text=label.upper(), bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 0))
            tk.Label(box, textvariable=self.dash_vars[key], bg=PANEL, fg=TEXT, font=("Consolas", 10), wraplength=500, justify="left").pack(anchor="w", pady=(2, 4))
        integrity = ttk.LabelFrame(lower, text=self.t("integrity"), padding=14)
        integrity.pack(side="left", fill="both", expand=True)
        self.validation_var = tk.StringVar()
        self.validation_label = tk.Label(integrity, textvariable=self.validation_var, bg=PANEL, fg=GREEN, font=("Segoe UI", 13, "bold"), wraplength=450, justify="left")
        self.validation_label.pack(anchor="w", pady=(4, 12))
        tk.Label(integrity, text=self.t("offline"), bg=PANEL, fg=MUTED, wraplength=420, justify="left").pack(anchor="w")
        quick = ttk.LabelFrame(tab, text=self.t("quick"), padding=12); quick.pack(fill="x", pady=(16, 0))
        ttk.Button(quick, text=self.t("create_wallet"), command=self.create_wallet).pack(side="left", padx=4)
        ttk.Button(quick, text=self.t("open_mining"), command=lambda: self.notebook.select(self.pages["mining"])).pack(side="left", padx=4)
        ttk.Button(quick, text=self.t("open_lab"), command=lambda: self.notebook.select(self.pages["lab"])).pack(side="left", padx=4)

    def _build_mining(self):
        tab = self.tabs["mining"]
        self._heading(tab, self.t("mining_title"), self.t("mining_sub"))
        stats = ttk.Frame(tab); stats.pack(fill="x", pady=(0, 15))
        self.mining_vars = {}
        for label_key, key in (("session_rate", "rate"), ("attempt_count", "attempts"), ("mined_blocks", "blocks"), ("elapsed", "time")):
            self.mining_vars[key] = tk.StringVar(value="0")
            self._metric(stats, self.t(label_key), self.mining_vars[key])
        control = ttk.LabelFrame(tab, text=self.t("job_settings"), padding=15); control.pack(fill="x")
        self.miner_var = tk.StringVar()
        self._grid_label(control, self.t("miner"), 0)
        self.miner_combo = ttk.Combobox(control, textvariable=self.miner_var, state="readonly", width=58)
        self.miner_combo.grid(row=0, column=1, sticky="ew", padx=7, pady=7)
        self.difficulty_var = tk.IntVar(value=self.chain.difficulty)
        self._grid_label(control, self.t("diff"), 1)
        self.difficulty_spin = tk.Spinbox(control, from_=1, to=MAX_DIFFICULTY, textvariable=self.difficulty_var, width=9, bg="#f8fafc", fg="#0b1220", insertbackground="#0b1220", selectbackground="#2563eb", selectforeground="#ffffff", relief="solid", bd=1, font=("Segoe UI", 11))
        self.difficulty_spin.grid(row=1, column=1, sticky="w", padx=7, pady=7)
        self.blocks_per_job_var = tk.IntVar(value=1)
        self._grid_label(control, self.t("block_count"), 2)
        self.blocks_spin = tk.Spinbox(control, from_=1, to=10, textvariable=self.blocks_per_job_var, width=9, bg="#f8fafc", fg="#0b1220", insertbackground="#0b1220", selectbackground="#2563eb", selectforeground="#ffffff", relief="solid", bd=1, font=("Segoe UI", 11))
        self.blocks_spin.grid(row=2, column=1, sticky="w", padx=7, pady=7)
        self.include_pending_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control, text=self.t("include_pending"), variable=self.include_pending_var).grid(row=3, column=1, sticky="w", padx=7, pady=7)
        self.auto_mining_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control, text=("Automatisch weiter minen, bis du stoppst" if self.lang == "de" else "Keep mining automatically until you stop"), variable=self.auto_mining_var).grid(row=4, column=1, sticky="w", padx=7, pady=7)
        ttk.Label(control, text=self.t("reward_info"), style="Muted.TLabel").grid(row=5, column=1, sticky="w", padx=7, pady=5)
        buttons = ttk.Frame(control); buttons.grid(row=6, column=1, sticky="w", padx=7, pady=10)
        self.mine_button = ttk.Button(buttons, text=self.t("start_mining"), style="Accent.TButton", command=self.mine)
        self.mine_button.pack(side="left", padx=(0, 8))
        self.stop_button = ttk.Button(buttons, text=self.t("stop_mining"), command=self.stop_mining, state="disabled")
        self.stop_button.pack(side="left")
        control.columnconfigure(1, weight=1)
        self.mining_status = tk.StringVar(value=self.t("mining_idle"))
        ttk.Label(tab, textvariable=self.mining_status, style="Muted.TLabel", wraplength=1100).pack(anchor="w", pady=(14, 5))
        self.mining_progress = ttk.Progressbar(tab, mode="indeterminate")
        self.mining_progress.pack(fill="x", pady=(0, 10))
        ttk.Label(tab, text=self.t("cpu_only"), style="Muted.TLabel").pack(anchor="w")

    def _grid_label(self, parent, text, row):
        ttk.Label(parent, text=text).grid(row=row, column=0, sticky="w", padx=7, pady=7)

    def _build_wallets(self):
        tab = self.tabs["wallets"]
        top = ttk.Frame(tab); top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=self.t("wallet_title"), style="Title.TLabel").pack(side="left")
        ttk.Button(top, text=self.t("create_wallet"), command=self.create_wallet).pack(side="right")
        self.wallet_tree = ttk.Treeview(tab, columns=("address", "confirmed", "available"), show="headings", height=12)
        for col, key, width in (("address", "address", 650), ("confirmed", "confirmed", 140), ("available", "available", 140)):
            self.wallet_tree.heading(col, text=self.t(key)); self.wallet_tree.column(col, width=width, anchor="w" if col == "address" else "center")
        self.wallet_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text=self.t("wallet_note"), style="Muted.TLabel").pack(anchor="w", pady=(10, 0))

    def _build_transactions(self):
        tab = self.tabs["transactions"]
        self._heading(tab, self.t("tx_title"), self.t("tx_sub"))
        form = ttk.LabelFrame(tab, text=self.t("tx_title"), padding=14); form.pack(fill="x")
        self.sender_var = tk.StringVar(); self.recipient_var = tk.StringVar(); self.amount_var = tk.StringVar(value="10")
        self.sender_combo = ttk.Combobox(form, textvariable=self.sender_var, state="readonly", width=60)
        self.recipient_combo = ttk.Combobox(form, textvariable=self.recipient_var, state="readonly", width=60)
        self._grid_label(form, self.t("sender"), 0); self.sender_combo.grid(row=0, column=1, sticky="ew", padx=7, pady=7)
        self._grid_label(form, self.t("recipient"), 1); self.recipient_combo.grid(row=1, column=1, sticky="ew", padx=7, pady=7)
        self._grid_label(form, self.t("amount"), 2); ttk.Entry(form, textvariable=self.amount_var, width=15).grid(row=2, column=1, sticky="w", padx=7, pady=7)
        ttk.Button(form, text=self.t("queue_tx"), style="Accent.TButton", command=self.send_transaction).grid(row=3, column=1, sticky="w", padx=7, pady=9)
        form.columnconfigure(1, weight=1)
        ttk.Label(tab, text=self.t("pending_title"), style="Section.TLabel").pack(anchor="w", pady=(18, 8))
        self.pending_tree = ttk.Treeview(tab, columns=("sender", "recipient", "amount", "id"), show="headings", height=10)
        for col, title, width in (("sender", self.t("sender"), 260), ("recipient", self.t("recipient"), 260), ("amount", self.t("amount"), 100), ("id", "Transaction ID", 400)):
            self.pending_tree.heading(col, text=title); self.pending_tree.column(col, width=width, anchor="w")
        self.pending_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text=self.t("tx_note"), style="Muted.TLabel").pack(anchor="w", pady=(9, 0))

    def _build_explorer(self):
        tab = self.tabs["explorer"]
        self._heading(tab, self.t("explorer_title"), self.t("explorer_sub"))
        self.block_tree = ttk.Treeview(tab, columns=("index", "difficulty", "nonce", "hash"), show="headings", height=12)
        for col, title, width in (("index", self.t("block"), 70), ("difficulty", self.t("difficulty"), 90), ("nonce", self.t("nonce"), 110), ("hash", self.t("hash"), 720)):
            self.block_tree.heading(col, text=title); self.block_tree.column(col, width=width, anchor="w")
        self.block_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text=self.t("block_details"), style="Section.TLabel").pack(anchor="w", pady=(13, 6))
        self.block_details = tk.Text(tab, height=13, wrap="word", bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", padx=12, pady=10, font=("Consolas", 9))
        self.block_details.pack(fill="both", expand=True)
        self.block_tree.bind("<<TreeviewSelect>>", self.show_block_details)

    def _build_lab(self):
        tab = self.tabs["lab"]
        self._heading(tab, self.t("lab_title"), self.t("lab_sub"))
        warning = tk.Frame(tab, bg="#3b2630", padx=12, pady=10); warning.pack(fill="x", pady=(0, 14))
        tk.Label(warning, text=self.t("sandbox"), bg="#3b2630", fg="#fda4af", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(warning, text=self.t("sandbox_note"), bg="#3b2630", fg="#ffe4e6", wraplength=1050, justify="left").pack(anchor="w", pady=(3, 0))
        control = ttk.LabelFrame(tab, text=self.t("lab_settings"), padding=14); control.pack(fill="x")
        self.lab_block_var = tk.StringVar()
        self._grid_label(control, self.t("target_block"), 0)
        self.lab_block_combo = ttk.Combobox(control, textvariable=self.lab_block_var, state="readonly", width=16)
        self.lab_block_combo.grid(row=0, column=1, sticky="w", padx=7, pady=7)
        self.lab_field_var = tk.StringVar(value="data")
        self._grid_label(control, self.t("field"), 1)
        self.lab_field_combo = ttk.Combobox(control, textvariable=self.lab_field_var, state="readonly", width=22)
        self.lab_field_combo.grid(row=1, column=1, sticky="w", padx=7, pady=7)
        self.lab_value_var = tk.StringVar(value="modified by BCC laboratory")
        self._grid_label(control, self.t("new_value"), 2)
        ttk.Entry(control, textvariable=self.lab_value_var, width=70).grid(row=2, column=1, sticky="ew", padx=7, pady=7)
        ttk.Label(control, text=self.t("lab_hint"), style="Muted.TLabel", wraplength=1000).grid(row=3, column=1, sticky="w", padx=7, pady=5)
        actions = ttk.Frame(control); actions.grid(row=4, column=1, sticky="w", padx=7, pady=10)
        ttk.Button(actions, text=self.t("run_experiment"), style="Accent.TButton", command=self.run_lab_experiment).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text=self.t("reset_lab"), command=self.reset_lab).pack(side="left")
        control.columnconfigure(1, weight=1)
        result = ttk.LabelFrame(tab, text=self.t("lab_result"), padding=14); result.pack(fill="both", expand=True, pady=(15, 0))
        self.lab_status = tk.StringVar(value=self.t("lab_none"))
        self.lab_status_label = tk.Label(result, textvariable=self.lab_status, bg=PANEL, fg=TEXT, font=("Segoe UI", 11, "bold"), justify="left", wraplength=1050)
        self.lab_status_label.pack(anchor="w", pady=(0, 10))
        self.lab_detail = tk.Text(result, height=16, wrap="word", bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", padx=12, pady=10, font=("Consolas", 9))
        self.lab_detail.pack(fill="both", expand=True)

    def _build_events(self):
        tab = self.tabs["events"]
        self._heading(tab, self.t("events_title"), self.t("events_sub"))
        self.activity_tree = ttk.Treeview(tab, columns=("time", "category", "details"), show="headings", height=22)
        self.activity_tree.heading("time", text="Zeit" if self.lang == "de" else "Time")
        self.activity_tree.heading("category", text="Kategorie" if self.lang == "de" else "Category")
        self.activity_tree.heading("details", text="Aktivität / Details" if self.lang == "de" else "Activity / details")
        self.activity_tree.column("time", width=100, anchor="center")
        self.activity_tree.column("category", width=170, anchor="w")
        self.activity_tree.column("details", width=950, anchor="w")
        self.activity_tree.pack(fill="both", expand=True)
        ttk.Button(tab, text=self.t("clear"), command=self.clear_events).pack(anchor="e", pady=(8, 0))
        for line in self.event_messages:
            self.activity_tree.insert("", "end", values=tuple(line.split(" | ", 2)) if " | " in line else ("", "Info", line))

    def log_event(self, message, category="Info"):
        timestamp = time.strftime("%H:%M:%S")
        line = f"{timestamp} | {category} | {message}"
        self.event_messages.append(line)
        if hasattr(self, "activity_tree"):
            self.activity_tree.insert("", "end", values=(timestamp, category, message))
            self.activity_tree.yview_moveto(1.0)

    def clear_events(self):
        self.event_messages.clear()
        self.activity_tree.delete(*self.activity_tree.get_children())

    def _save(self):
        save_state(SAVE_PATH, self.chain, self.wallets)

    def save_now(self):
        try:
            self._save()
            self.status_var.set(self.t("saved"))
            self.log_event(self.t("saved"))
        except OSError as exc:
            messagebox.showerror(self.t("save_failed"), str(exc))

    def _on_close(self):
        if self.mining_active:
            messagebox.showinfo("BCC", self.t("close_mining"))
            return
        try:
            self._save()
        except OSError as exc:
            if not messagebox.askyesno("BCC", f"{self.t('save_failed')}:\n{exc}\n\nClose without saving?"):
                return
        self.destroy()

    def _after_change(self, message):
        try:
            self._save()
        except OSError as exc:
            messagebox.showerror(self.t("save_failed"), str(exc))
        self.status_var.set(message)
        self.log_event(message)
        self.refresh_all()

    def create_wallet(self):
        if self.mining_active:
            messagebox.showinfo("BCC", self.t("mining_busy")); return
        wallet = self.chain.create_wallet()
        self.wallets.append(wallet)
        self._after_change(f"{self.t('create_wallet')}: {wallet.address}")

    def mine(self):
        if self.mining_active:
            return
        address = self.miner_var.get()
        if not address:
            messagebox.showinfo("BCC", self.t("wallet_required")); return
        try:
            difficulty = int(self.difficulty_var.get())
            block_count = int(self.blocks_per_job_var.get())
            if not 1 <= difficulty <= MAX_DIFFICULTY:
                raise ValueError(f"Difficulty must be between 1 and {MAX_DIFFICULTY}.")
            if not 1 <= block_count <= 10:
                raise ValueError("Block count must be between 1 and 10.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror(self.t("mining_error"), str(exc)); return

        self.chain.difficulty = difficulty
        working_chain = deepcopy(self.chain)
        include_pending = self.include_pending_var.get()
        continuous = self.auto_mining_var.get()
        self.stop_event.clear()
        self.mining_active = True
        self.mine_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.mining_progress.start(12)
        self.mining_status.set(self.t("mining_running"))
        self.log_event(f"Mining gestartet · Schwierigkeit={difficulty} · automatisch={continuous}", "Mining")

        def worker():
            total_attempts = 0
            started = time.perf_counter()
            mined = 0
            error = None
            try:
                while not self.stop_event.is_set():
                    for number in range(block_count):
                        if self.stop_event.is_set():
                            break
                        pending_for_this_block = include_pending and mined == 0
                        if pending_for_this_block:
                            block = working_chain.mine_pending_transactions(address)
                        else:
                            block = working_chain.mine_block({
                                "type": "transaction_block",
                                "transactions": [],
                                "reward": {"recipient": address, "amount": DEMO_MINING_REWARD},
                            })
                        attempts = block.nonce + 1
                        total_attempts += attempts
                        mined += 1
                        self.after(0, self._mining_block_progress, deepcopy(working_chain), block.to_dict(), attempts, mined)
                    if not continuous:
                        break
            except Exception as exc:
                error = exc
            elapsed = max(time.perf_counter() - started, 1e-9)
            self.after(0, self._mining_finished, working_chain, total_attempts, mined, elapsed, error)

        threading.Thread(target=worker, name="BCC-CPU-Miner", daemon=True).start()

    def _mining_block_progress(self, chain_snapshot, block_data, attempts, mined):
        self.chain = chain_snapshot
        self.log_event(f"Block #{block_data['index']} gefunden · {attempts:,} Hashes · Reward: {DEMO_MINING_REWARD} BCC an {block_data['data']['reward']['recipient']}", "Mining / Auszahlung")
        for tx in block_data["data"].get("transactions", []):
            self.log_event(f"Transaktion bestätigt · {tx['amount']} BCC · {tx['sender']} → {tx['recipient']} · ID {tx['transaction_id']}", "Transaktion")
        self.refresh_all()

    def stop_mining(self):
        self.stop_event.set()
        self.mining_status.set(self.t("mining_stopped"))
        self.log_event("Stop angefordert; aktueller Block wird noch fertig gemint.", "Mining")

    def _mining_finished(self, working_chain, attempts, mined, elapsed, error):
        self.mining_active = False
        self.mining_progress.stop()
        self.mine_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        if error is not None:
            messagebox.showerror(self.t("mining_error"), str(error))
            self.mining_status.set(str(error))
            self.log_event(f"{self.t('mining_error')}: {error}", "Fehler")
            return
        if mined:
            self.chain = working_chain
            self.mining_stats["blocks"] += mined
            self.mining_stats["attempts"] += attempts
            self.mining_stats["seconds"] += elapsed
            self.mining_stats["last_seconds"] = elapsed
            self.mining_stats["last_hash"] = self.chain.latest_block.hash
            rate = attempts / elapsed
            self.mining_status.set(
                f"{self.t('mining_stopped') if self.stop_event.is_set() else self.t('mining_done')} "
                f"· {mined} blocks · {attempts:,} hashes · {elapsed:.2f} s · {rate:,.0f} H/s"
            )
            self._after_change(f"{mined} block(s) mined · {attempts:,} hashes · {rate:,.0f} H/s")
        else:
            self.mining_status.set(self.t("mining_idle"))
        self.refresh_all()

    def send_transaction(self):
        if self.mining_active:
            messagebox.showinfo("BCC", self.t("mining_busy")); return
        try:
            amount = int(self.amount_var.get().strip())
            tx = self.chain.submit_transaction(self.sender_var.get(), self.recipient_var.get(), amount)
            self.log_event(f"{tx.amount} BCC vorgemerkt · {tx.sender} → {tx.recipient} · ID {tx.transaction_id}", "Transaktion")
            self._after_change(f"{self.t('queue_tx')}: {tx.transaction_id}")
        except (ValueError, TypeError) as exc:
            messagebox.showerror(self.t("tx_error"), str(exc))

    def run_lab_experiment(self):
        if len(self.chain.blocks) < 2:
            messagebox.showinfo("BCC", self.t("lab_need_block")); return
        try:
            block_index = int(self.lab_block_var.get().split(" ")[0].replace("#", ""))
            field = self.lab_field_var.get()
            value = self.lab_value_var.get()
            experiment = deepcopy(self.chain)
            block = experiment.blocks[block_index]
            if field == "data":
                block.data["laboratory_value"] = value
            elif field == "nonce":
                block.nonce = int(value)
            elif field == "hash":
                block.hash = value
            elif field == "difficulty":
                difficulty = int(value)
                if not 0 <= difficulty <= MAX_DIFFICULTY:
                    raise ValueError(f"Difficulty must be between 0 and {MAX_DIFFICULTY}.")
                block.difficulty = difficulty
            else:
                raise ValueError("Unknown experiment field.")
        except (ValueError, IndexError, tk.TclError) as exc:
            messagebox.showerror("Laboratory", str(exc)); return

        original_snapshot = self.chain.to_dict()
        valid, reason = experiment.validate()
        original_valid, original_reason = self.chain.validate()
        original_unchanged = self.chain.to_dict() == original_snapshot
        self.lab_chain = experiment
        self.lab_status.set(
            f"{self.t('experiment_valid') if valid else self.t('experiment_invalid')}\n"
            f"{self.t('lab_original')}: {self.t('yes') if original_unchanged else self.t('no')}\n"
            f"Original chain: {self.t('valid') if original_valid else self.t('invalid')} · {original_reason}"
        )
        self.lab_status_label.configure(fg=GREEN if original_unchanged and not valid else RED)
        report = {
            "experiment_target_block": block_index,
            "changed_field": field,
            "entered_value": value,
            "experiment_copy_validation": {"valid": valid, "message": reason},
            "original_chain_validation": {"valid": original_valid, "message": original_reason},
            "original_unchanged": original_unchanged,
            "lesson": "Changing a block field without rebuilding the proof-of-work invalidates the block. The experiment is isolated from the saved chain.",
            "experiment_block": experiment.blocks[block_index].to_dict(),
        }
        self.lab_detail.delete("1.0", "end")
        self.lab_detail.insert("1.0", json.dumps(report, indent=2, ensure_ascii=False))
        self.log_event(f"Laboratory experiment on block {block_index}: field={field}; valid={valid}; original unchanged={original_unchanged}")

    def reset_lab(self):
        self.lab_chain = None
        self.lab_status.set(self.t("copy_discarded"))
        self.lab_status_label.configure(fg=GREEN)
        self.lab_detail.delete("1.0", "end")
        self.log_event(self.t("copy_discarded"))

    def refresh_all(self):
        valid, reason = self.chain.validate()
        for key, value in (("blocks", len(self.chain.blocks)), ("wallet_count", len(self.wallets)),
                           ("pending", len(self.chain.pending_transactions)), ("difficulty", self.chain.difficulty)):
            self.metric_vars[key].set(str(value))
        self.validation_var.set(f"{self.t('valid') if valid else self.t('invalid')} · {reason}")
        self.validation_label.configure(fg=GREEN if valid else RED)
        addresses = [wallet.address for wallet in self.wallets]
        for combo in (self.miner_combo, self.sender_combo, self.recipient_combo):
            combo["values"] = addresses
        if addresses:
            if self.miner_var.get() not in addresses: self.miner_var.set(addresses[0])
            if self.sender_var.get() not in addresses: self.sender_var.set(addresses[0])
            if self.recipient_var.get() not in addresses: self.recipient_var.set(addresses[1] if len(addresses) > 1 else addresses[0])
        self.wallet_tree.delete(*self.wallet_tree.get_children())
        for wallet in self.wallets:
            self.wallet_tree.insert("", "end", values=(wallet.address, self.chain.get_balance(wallet.address), self.chain.get_available_balance(wallet.address)))
        self.pending_tree.delete(*self.pending_tree.get_children())
        for tx in self.chain.pending_transactions:
            self.pending_tree.insert("", "end", values=(tx.sender, tx.recipient, tx.amount, tx.transaction_id))
        self.block_tree.delete(*self.block_tree.get_children())
        for block in self.chain.blocks:
            self.block_tree.insert("", "end", iid=str(block.index), values=(block.index, block.difficulty, block.nonce, block.hash))
        self.lab_block_combo["values"] = [f"#{b.index} · {b.hash[:12]}" for b in self.chain.blocks[1:]]
        if self.chain.blocks[1:] and self.lab_block_var.get() not in self.lab_block_combo["values"]:
            self.lab_block_var.set(self.lab_block_combo["values"][-1])

        total_time = self.mining_stats["seconds"]
        total_attempts = self.mining_stats["attempts"]
        rate = total_attempts / total_time if total_time else 0
        self.dash_vars["rate"].set(f"{rate:,.0f} H/s")
        self.dash_vars["attempts"].set(f"{total_attempts:,}")
        self.dash_vars["time"].set(f"{self.mining_stats['last_seconds']:.3f} s" if self.mining_stats["blocks"] else "—")
        self.dash_vars["hash"].set(self.mining_stats["last_hash"])
        self.mining_vars["rate"].set(f"{rate:,.0f} H/s")
        self.mining_vars["attempts"].set(f"{total_attempts:,}")
        self.mining_vars["blocks"].set(str(self.mining_stats["blocks"]))
        self.mining_vars["time"].set(f"{total_time:.2f} s")

    def show_block_details(self, _event=None):
        selection = self.block_tree.selection()
        if not selection: return
        block = self.chain.blocks[int(selection[0])]
        self.block_details.delete("1.0", "end")
        self.block_details.insert("1.0", json.dumps(block.to_dict(), indent=2, ensure_ascii=False))


def main() -> int:
    app = BCCApplication()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
