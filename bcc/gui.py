"""Dark desktop UI for the local BCC educational blockchain."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json
import time
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from .blockchain import Blockchain, DEMO_MINING_REWARD
from .lab import tamper_latest_block, verify_original_unchanged
from .storage import load_state, save_state
from .wallet import Wallet

APP_TITLE = "BCC – ByteCore Coin | Local Learning Lab"
SAVE_PATH = Path.home() / ".bcc_bytecore_demo" / "bcc_demo_data.json"
BG = "#0b1220"
PANEL = "#121e30"
PANEL_ALT = "#18263a"
BORDER = "#263a52"
TEXT = "#e6eef8"
MUTED = "#91a4ba"
ACCENT = "#38bdf8"
GREEN = "#34d399"
RED = "#fb7185"
FONT = ("Segoe UI", 10)


class BCCApplication(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1420x900")
        self.minsize(1120, 740)
        self.configure(bg=BG)
        self.chain = Blockchain(difficulty=3)
        self.wallets: list[Wallet] = []
        self.mining_stats = {"blocks": 0, "attempts": 0, "seconds": 0.0, "last_attempts": 0, "last_seconds": 0.0, "last_hash": "—"}
        self.mining_active = False
        self.event_messages: list[str] = []
        self.lab_chain: Blockchain | None = None
        self.lab_original_snapshot: dict | None = None
        self._load_existing_state()
        self._configure_style()
        self._build_ui()
        self.refresh_all()
        self.log_event("BCC desktop application started in local demo mode")
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_existing_state(self) -> None:
        if SAVE_PATH.exists():
            try:
                self.chain, self.wallets = load_state(SAVE_PATH)
            except Exception as exc:
                messagebox.showwarning("Save file not loaded", f"A fresh demo chain will be used.\n\n{exc}")

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, font=FONT)
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=TEXT, font=FONT)
        style.configure("Muted.TLabel", foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground=TEXT)
        style.configure("Section.TLabel", font=("Segoe UI", 14, "bold"), foreground=ACCENT)
        style.configure("Metric.TLabel", font=("Segoe UI", 25, "bold"), foreground=TEXT, background=PANEL)
        style.configure("MetricName.TLabel", font=("Segoe UI", 9), foreground=MUTED, background=PANEL)
        style.configure("TLabelFrame", background=PANEL, foreground=ACCENT, bordercolor=BORDER, relief="solid")
        style.configure("TLabelFrame.Label", background=PANEL, foreground=ACCENT, font=("Segoe UI", 10, "bold"))
        style.configure("TButton", background=PANEL_ALT, foreground=TEXT, bordercolor=BORDER, padding=(12, 8), font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#24415e"), ("disabled", "#1a2636")], foreground=[("disabled", MUTED)])
        style.configure("Accent.TButton", background="#075985", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#0369a1")])
        style.configure("TEntry", fieldbackground=PANEL_ALT, foreground=TEXT, insertcolor=TEXT, bordercolor=BORDER)
        style.configure("TCombobox", fieldbackground=PANEL_ALT, background=PANEL_ALT, foreground=TEXT, arrowcolor=TEXT)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL_ALT)], foreground=[("readonly", TEXT)])
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(2, 4, 2, 0))
        style.configure("TNotebook.Tab", background=PANEL_ALT, foreground=MUTED, padding=(16, 10), bordercolor=BORDER)
        style.map("TNotebook.Tab", background=[("selected", "#075985"), ("active", "#1e3a56")], foreground=[("selected", "#ffffff"), ("active", TEXT)])
        style.configure("Treeview", background=PANEL_ALT, fieldbackground=PANEL_ALT, foreground=TEXT, rowheight=30, bordercolor=BORDER)
        style.configure("Treeview.Heading", background=PANEL, foreground=ACCENT, padding=8, font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#075985")], foreground=[("selected", "#ffffff")])
        style.configure("TProgressbar", troughcolor=PANEL_ALT, background=ACCENT, bordercolor=BORDER)

    def _build_ui(self) -> None:
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=24, pady=(18, 12))
        left = tk.Frame(header, bg=BG)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="BYTECORE COIN", bg=BG, fg=ACCENT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(left, text="Local Learning Lab", bg=BG, fg=TEXT, font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(left, text="BLOCKCHAIN · PROOF OF WORK · TRANSACTIONS · EXPERIMENTS", bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        tk.Label(header, text="OFFLINE DEMO  •  NO REAL VALUE", bg="#123b36", fg=GREEN, font=("Segoe UI", 9, "bold"), padx=12, pady=8).pack(side="right", anchor="n")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self.tabs: dict[str, ttk.Frame] = {}
        for key, title in (("dashboard", "Overview"), ("mining", "Mining"), ("wallets", "Wallets"), ("transactions", "Transactions"), ("explorer", "Explorer"), ("lab", "Laboratory"), ("events", "Event Log")):
            frame = ttk.Frame(self.notebook, padding=18)
            self.tabs[key] = frame
            self.notebook.add(frame, text=title)
        self._build_dashboard()
        self._build_mining()
        self._build_wallets()
        self._build_transactions()
        self._build_explorer()
        self._build_lab()
        self._build_events()

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=22, pady=(0, 12))
        self.status_var = tk.StringVar(value="Ready · Local demo")
        tk.Label(footer, textvariable=self.status_var, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="left")
        ttk.Button(footer, text="Save local demo", command=self.save_now).pack(side="right")

    def _heading(self, parent, title: str, subtitle: str = "") -> None:
        ttk.Label(parent, text=title, style="Title.TLabel").pack(anchor="w")
        if subtitle:
            ttk.Label(parent, text=subtitle, style="Muted.TLabel").pack(anchor="w", pady=(3, 14))

    def _metric_card(self, parent, name: str, key: str) -> None:
        card = ttk.Frame(parent, style="Panel.TFrame", padding=14)
        card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(card, text=name.upper(), bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        var = tk.StringVar(value="0")
        self.metric_vars[key] = var
        tk.Label(card, textvariable=var, bg=PANEL, fg=TEXT, font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(8, 0))

    def _build_dashboard(self) -> None:
        tab = self.tabs["dashboard"]
        self._heading(tab, "Network overview", "A live overview of this computer's local demonstration chain.")
        self.metric_vars: dict[str, tk.StringVar] = {}
        row = ttk.Frame(tab)
        row.pack(fill="x", pady=(4, 18))
        for name, key in (("Blocks", "blocks"), ("Demo wallets", "wallets"), ("Pending transfers", "pending"), ("Difficulty", "difficulty")):
            self._metric_card(row, name, key)

        lower = ttk.Frame(tab)
        lower.pack(fill="both", expand=True)
        mining = ttk.LabelFrame(lower, text="Mining snapshot", padding=14)
        mining.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.dash_hashrate = tk.StringVar(value="0 H/s")
        self.dash_attempts = tk.StringVar(value="0")
        self.dash_time = tk.StringVar(value="—")
        self.dash_last_hash = tk.StringVar(value="—")
        for label, var in (("SESSION HASHRATE", self.dash_hashrate), ("TOTAL HASH ATTEMPTS", self.dash_attempts), ("LAST BLOCK TIME", self.dash_time), ("LAST BLOCK HASH", self.dash_last_hash)):
            tk.Label(mining, text=label, bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(7, 0))
            tk.Label(mining, textvariable=var, bg=PANEL, fg=TEXT, font=("Consolas", 10), wraplength=500, justify="left").pack(anchor="w", pady=(2, 4))
        status = ttk.LabelFrame(lower, text="Chain integrity", padding=14)
        status.pack(side="left", fill="both", expand=True)
        self.validation_var = tk.StringVar()
        self.validation_label = tk.Label(status, textvariable=self.validation_var, bg=PANEL, fg=GREEN, font=("Segoe UI", 13, "bold"), wraplength=440, justify="left")
        self.validation_label.pack(anchor="w", pady=(4, 12))
        tk.Label(status, text="All balances and blocks shown here belong to this local demo only.", bg=PANEL, fg=MUTED, wraplength=430, justify="left").pack(anchor="w")

        actions = ttk.LabelFrame(tab, text="Quick actions", padding=12)
        actions.pack(fill="x", pady=(18, 0))
        ttk.Button(actions, text="Create demo wallet", command=self.create_wallet).pack(side="left", padx=4)
        ttk.Button(actions, text="Open mining", command=lambda: self.notebook.select(self.tabs["mining"])).pack(side="left", padx=4)
        ttk.Button(actions, text="Open laboratory", command=lambda: self.notebook.select(self.tabs["lab"])).pack(side="left", padx=4)

    def _build_mining(self) -> None:
        tab = self.tabs["mining"]
        self._heading(tab, "Mining monitor", "CPU proof-of-work mining on this machine. GPU and pool mining are not implemented yet.")
        stats = ttk.Frame(tab)
        stats.pack(fill="x", pady=(0, 16))
        self.mining_vars: dict[str, tk.StringVar] = {}
        for name, key in (("Session hashrate", "rate"), ("Hashes tried", "attempts"), ("Blocks mined", "blocks"), ("Mining time", "time")):
            card = ttk.Frame(stats, style="Panel.TFrame", padding=14)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(card, text=name.upper(), bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            var = tk.StringVar(value="0")
            self.mining_vars[key] = var
            tk.Label(card, textvariable=var, bg=PANEL, fg=ACCENT, font=("Segoe UI", 21, "bold")).pack(anchor="w", pady=(8, 0))
        control = ttk.LabelFrame(tab, text="Start a local mining job", padding=14)
        control.pack(fill="x")
        ttk.Label(control, text="Miner demo wallet").grid(row=0, column=0, sticky="w", padx=5, pady=7)
        self.miner_var = tk.StringVar()
        self.miner_combo = ttk.Combobox(control, textvariable=self.miner_var, state="readonly", width=62)
        self.miner_combo.grid(row=0, column=1, sticky="w", padx=5, pady=7)
        self.mine_button = ttk.Button(control, text="Start mining · reward 50 BCC", style="Accent.TButton", command=self.mine)
        self.mine_button.grid(row=0, column=2, padx=12, pady=7)
        ttk.Label(control, text="Difficulty (leading zeroes)").grid(row=1, column=0, sticky="w", padx=5, pady=7)
        self.difficulty_var = tk.IntVar(value=self.chain.difficulty)
        self.difficulty_scale = ttk.Scale(control, from_=1, to=5, orient="horizontal", command=self._difficulty_preview)
        self.difficulty_scale.set(self.chain.difficulty)
        self.difficulty_scale.grid(row=1, column=1, sticky="ew", padx=5, pady=7)
        self.difficulty_value = tk.StringVar(value=str(self.chain.difficulty))
        ttk.Label(control, textvariable=self.difficulty_value).grid(row=1, column=2, sticky="w", padx=5)
        ttk.Button(control, text="Apply difficulty to next blocks", command=self.apply_difficulty).grid(row=2, column=1, sticky="w", padx=5, pady=8)
        control.columnconfigure(1, weight=1)
        self.mining_status = tk.StringVar(value="Idle · waiting for a mining job")
        tk.Label(tab, textvariable=self.mining_status, bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(16, 4))
        self.mining_progress = ttk.Progressbar(tab, mode="indeterminate")
        self.mining_progress.pack(fill="x", pady=(0, 12))
        ttk.Label(tab, text="Mining statistics are measured for this application session. The current reference miner is CPU-only and runs locally.", style="Muted.TLabel").pack(anchor="w")

    def _build_wallets(self) -> None:
        tab = self.tabs["wallets"]
        top = ttk.Frame(tab)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text="Demo wallet directory", style="Title.TLabel").pack(side="left")
        ttk.Button(top, text="Create wallet", command=self.create_wallet).pack(side="right")
        self.wallet_tree = ttk.Treeview(tab, columns=("address", "confirmed", "available"), show="headings")
        for col, title, width in (("address", "Demo address", 650), ("confirmed", "Confirmed BCC", 150), ("available", "Available BCC", 150)):
            self.wallet_tree.heading(col, text=title)
            self.wallet_tree.column(col, width=width, anchor="w" if col == "address" else "center")
        self.wallet_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="These are random demo identifiers only. No private keys, seed phrases or real wallet functions exist.", style="Muted.TLabel").pack(anchor="w", pady=(10, 0))

    def _build_transactions(self) -> None:
        tab = self.tabs["transactions"]
        self._heading(tab, "Transaction workshop", "Queue a transfer and then mine a block to confirm it.")
        form = ttk.LabelFrame(tab, text="New demo transfer", padding=14)
        form.pack(fill="x")
        self.sender_var = tk.StringVar()
        self.recipient_var = tk.StringVar()
        self.amount_var = tk.StringVar(value="10")
        for row, label, var in ((0, "Sender", self.sender_var), (1, "Recipient", self.recipient_var)):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=6, pady=7)
            combo = ttk.Combobox(form, textvariable=var, state="readonly", width=66)
            combo.grid(row=row, column=1, sticky="w", padx=6, pady=7)
            if row == 0:
                self.sender_combo = combo
            else:
                self.recipient_combo = combo
        ttk.Label(form, text="Amount (whole BCC)").grid(row=2, column=0, sticky="w", padx=6, pady=7)
        ttk.Entry(form, textvariable=self.amount_var, width=18).grid(row=2, column=1, sticky="w", padx=6, pady=7)
        ttk.Button(form, text="Queue transaction", style="Accent.TButton", command=self.send_transaction).grid(row=3, column=1, sticky="w", padx=6, pady=10)
        ttk.Label(tab, text="Pending transfers", style="Section.TLabel").pack(anchor="w", pady=(20, 8))
        self.pending_tree = ttk.Treeview(tab, columns=("sender", "recipient", "amount", "id"), show="headings")
        for col, title, width in (("sender", "Sender", 280), ("recipient", "Recipient", 280), ("amount", "Amount", 90), ("id", "Transaction ID", 390)):
            self.pending_tree.heading(col, text=title)
            self.pending_tree.column(col, width=width, anchor="w")
        self.pending_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="Pending transfers reduce the sender's available balance but do not change confirmed balances until mined.", style="Muted.TLabel").pack(anchor="w", pady=(9, 0))

    def _build_explorer(self) -> None:
        tab = self.tabs["explorer"]
        self._heading(tab, "Blockchain explorer", "Inspect every block, its proof-of-work values and its transaction data.")
        self.block_tree = ttk.Treeview(tab, columns=("index", "difficulty", "nonce", "hash"), show="headings", height=11)
        for col, title, width in (("index", "Block", 75), ("difficulty", "Difficulty", 100), ("nonce", "Nonce", 120), ("hash", "SHA-256 hash", 820)):
            self.block_tree.heading(col, text=title)
            self.block_tree.column(col, width=width, anchor="w")
        self.block_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="Selected block · raw JSON", style="Section.TLabel").pack(anchor="w", pady=(14, 6))
        self.block_details = tk.Text(tab, height=12, wrap="word", bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", padx=12, pady=10, font=("Consolas", 9))
        self.block_details.pack(fill="both", expand=True)
        self.block_tree.bind("<<TreeviewSelect>>", self.show_block_details)

    def _build_lab(self) -> None:
        tab = self.tabs["lab"]
        self._heading(tab, "Blockchain laboratory", "Experiments run on a disposable copy. Your saved chain is never modified by laboratory actions.")
        warning = tk.Frame(tab, bg="#3b2630", padx=12, pady=10)
        warning.pack(fill="x", pady=(0, 14))
        tk.Label(warning, text="SAFE SANDBOX", bg="#3b2630", fg="#fda4af", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(warning, text="Changes below affect only the temporary experiment copy. Use Reset experiment to discard it.", bg="#3b2630", fg="#ffe4e6", wraplength=1000, justify="left").pack(anchor="w", pady=(3, 0))
        controls = ttk.LabelFrame(tab, text="Experiment 01 · Tamper with the latest block", padding=14)
        controls.pack(fill="x")
        ttk.Label(controls, text="Choose what to change in the disposable copy:").pack(anchor="w", pady=(0, 8))
        self.lab_field_var = tk.StringVar(value="data")
        for value, label in (("data", "Block data"), ("nonce", "Nonce"), ("hash", "Stored hash")):
            ttk.Radiobutton(controls, text=label, value=value, variable=self.lab_field_var).pack(side="left", padx=(0, 18))
        buttons = ttk.Frame(controls)
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(buttons, text="Create experiment copy", style="Accent.TButton", command=self.run_lab_experiment).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Reset / discard copy", command=self.reset_lab).pack(side="left")
        result = ttk.LabelFrame(tab, text="Experiment result", padding=14)
        result.pack(fill="both", expand=True, pady=(16, 0))
        self.lab_status = tk.StringVar(value="No experiment has been run yet.")
        self.lab_status_label = tk.Label(result, textvariable=self.lab_status, bg=PANEL, fg=TEXT, font=("Segoe UI", 12, "bold"), justify="left", wraplength=1050)
        self.lab_status_label.pack(anchor="w", pady=(0, 12))
        self.lab_detail = tk.Text(result, height=14, wrap="word", bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", padx=12, pady=10, font=("Consolas", 9))
        self.lab_detail.pack(fill="both", expand=True)
        ttk.Label(tab, text="More experiments (forks, simulated network partitions, invalid pool shares and chain replay) are planned, not yet implemented.", style="Muted.TLabel").pack(anchor="w", pady=(12, 0))

    def _build_events(self) -> None:
        tab = self.tabs["events"]
        self._heading(tab, "Application event log", "A local record of actions performed in this application session.")
        self.event_text = tk.Text(tab, wrap="word", bg=PANEL_ALT, fg=TEXT, insertbackground=TEXT, relief="flat", padx=12, pady=10, font=("Consolas", 9))
        self.event_text.pack(fill="both", expand=True)
        ttk.Button(tab, text="Clear visible log", command=self.clear_events).pack(anchor="e", pady=(8, 0))

    def log_event(self, message: str) -> None:
        stamp = time.strftime("%H:%M:%S")
        line = f"[{stamp}] {message}"
        self.event_messages.append(line)
        if hasattr(self, "event_text"):
            self.event_text.insert("end", line + "\n")
            self.event_text.see("end")

    def clear_events(self) -> None:
        self.event_messages.clear()
        self.event_text.delete("1.0", "end")

    def _save(self) -> None:
        save_state(SAVE_PATH, self.chain, self.wallets)

    def save_now(self) -> None:
        try:
            self._save()
            self.status_var.set(f"Saved locally · {SAVE_PATH}")
            self.log_event("Local demo state saved")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def _on_close(self) -> None:
        if self.mining_active:
            messagebox.showinfo("Mining in progress", "Please wait until the current local mining job has finished before closing BCC.")
            return
        try:
            self._save()
        except OSError as exc:
            if not messagebox.askyesno("Save failed", f"Could not save local demo data:\n{exc}\n\nClose without saving?"):
                return
        self.destroy()

    def _after_change(self, message: str) -> None:
        try:
            self._save()
        except OSError as exc:
            messagebox.showerror("Save failed", f"Change exists in memory but could not be saved:\n{exc}")
        self.status_var.set(message)
        self.log_event(message)
        self.refresh_all()

    def create_wallet(self) -> None:
        if self.mining_active:
            messagebox.showinfo("Mining in progress", "Wait for the current mining job to finish before changing the demo state.")
            return
        wallet = self.chain.create_wallet()
        self.wallets.append(wallet)
        self._after_change(f"Created demo wallet {wallet.address}")

    def _difficulty_preview(self, value: str) -> None:
        self.difficulty_value.set(str(round(float(value))))

    def apply_difficulty(self) -> None:
        if self.mining_active:
            messagebox.showinfo("Mining in progress", "Wait for the current mining job to finish before changing difficulty.")
            return
        value = round(float(self.difficulty_scale.get()))
        self.chain.difficulty = max(1, min(5, value))
        self._after_change(f"Mining difficulty set to {self.chain.difficulty} for future blocks")

    def mine(self) -> None:
        address = self.miner_var.get()
        if not address:
            messagebox.showinfo("Wallet required", "Create a demo wallet first and select it as miner.")
            return
        self.mining_active = True
        self.mine_button.configure(state="disabled")
        self.mining_progress.start(12)
        self.mining_status.set("Mining in progress · searching for a valid nonce…")
        self.log_event(f"Mining started · difficulty {self.chain.difficulty}")
        started = time.perf_counter()

        def worker() -> None:
            try:
                block = self.chain.mine_pending_transactions(address)
                elapsed = max(time.perf_counter() - started, 1e-9)
                self.after(0, self._mining_finished, block, elapsed, None)
            except Exception as exc:
                self.after(0, self._mining_finished, None, 0.0, exc)

        threading.Thread(target=worker, name="BCC-Local-Miner", daemon=True).start()

    def _mining_finished(self, block, elapsed: float, error) -> None:
        self.mining_active = False
        self.mining_progress.stop()
        self.mine_button.configure(state="normal")
        if error is not None:
            messagebox.showerror("Mining failed", str(error))
            self.mining_status.set(f"Mining failed · {error}")
            self.log_event(f"Mining failed · {error}")
            return
        attempts = block.nonce + 1
        self.mining_stats["blocks"] += 1
        self.mining_stats["attempts"] += attempts
        self.mining_stats["seconds"] += elapsed
        self.mining_stats["last_attempts"] = attempts
        self.mining_stats["last_seconds"] = elapsed
        self.mining_stats["last_hash"] = block.hash
        rate = attempts / elapsed
        self.mining_status.set(f"Block #{block.index} found · {attempts:,} hashes · {elapsed:.3f} s · {rate:,.0f} H/s")
        self._after_change(f"Mined block #{block.index} · {attempts:,} hashes · {rate:,.0f} H/s · +{DEMO_MINING_REWARD} demo BCC")

    def send_transaction(self) -> None:
        if self.mining_active:
            messagebox.showinfo("Mining in progress", "Wait for the current mining job to finish before queuing a transfer.")
            return
        try:
            amount = int(self.amount_var.get().strip())
            tx = self.chain.submit_transaction(self.sender_var.get(), self.recipient_var.get(), amount)
            self._after_change(f"Queued transfer {tx.transaction_id} · {amount} demo BCC")
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Transaction rejected", str(exc))

    def run_lab_experiment(self) -> None:
        if len(self.chain.blocks) < 2:
            messagebox.showinfo("Mine a block first", "Create at least one mined block in the Mining tab, then run this experiment.")
            return
        before = self.chain.to_dict()
        result = tamper_latest_block(self.chain, self.lab_field_var.get())
        self.lab_chain = result.chain_copy
        self.lab_original_snapshot = before
        unchanged = verify_original_unchanged(before, self.chain)
        state = "INVALID as expected" if not result.valid else "VALID"
        self.lab_status.set(f"{result.experiment}\nExperiment copy: {state} · Original chain unchanged: {'YES' if unchanged else 'NO'}")
        self.lab_status_label.configure(fg=GREEN if unchanged and not result.valid else RED)
        self.lab_detail.delete("1.0", "end")
        report = {
            "experiment": result.experiment,
            "validation_of_experiment_copy": {"valid": result.valid, "message": result.message},
            "original_chain": {"valid_before": result.original_valid, "unchanged_after_experiment": unchanged},
            "lesson": "A block change invalidates its stored proof-of-work hash. The source chain was not edited.",
            "experiment_copy_latest_block": self.lab_chain.latest_block.to_dict(),
        }
        self.lab_detail.insert("1.0", json.dumps(report, indent=2, ensure_ascii=False))
        self.log_event(f"Laboratory experiment: {result.experiment}; copy valid={result.valid}; original unchanged={unchanged}")

    def reset_lab(self) -> None:
        self.lab_chain = None
        self.lab_original_snapshot = None
        self.lab_status.set("Experiment copy discarded. The saved blockchain was not changed.")
        self.lab_status_label.configure(fg=GREEN)
        self.lab_detail.delete("1.0", "end")
        self.log_event("Laboratory experiment copy discarded")

    def refresh_all(self) -> None:
        valid, reason = self.chain.validate()
        self.metric_vars["blocks"].set(str(len(self.chain.blocks)))
        self.metric_vars["wallets"].set(str(len(self.wallets)))
        self.metric_vars["pending"].set(str(len(self.chain.pending_transactions)))
        self.metric_vars["difficulty"].set(str(self.chain.difficulty))
        self.validation_var.set(("● VALID · " if valid else "● INVALID · ") + reason)
        self.validation_label.configure(fg=GREEN if valid else RED)

        addresses = [wallet.address for wallet in self.wallets]
        for combo in (self.miner_combo, self.sender_combo, self.recipient_combo):
            combo["values"] = addresses
        if addresses:
            if self.miner_var.get() not in addresses:
                self.miner_var.set(addresses[0])
            if self.sender_var.get() not in addresses:
                self.sender_var.set(addresses[0])
            if self.recipient_var.get() not in addresses:
                self.recipient_var.set(addresses[1] if len(addresses) > 1 else addresses[0])

        self.wallet_tree.delete(*self.wallet_tree.get_children())
        for wallet in self.wallets:
            self.wallet_tree.insert("", "end", values=(wallet.address, self.chain.get_balance(wallet.address), self.chain.get_available_balance(wallet.address)))
        self.pending_tree.delete(*self.pending_tree.get_children())
        for tx in self.chain.pending_transactions:
            self.pending_tree.insert("", "end", values=(tx.sender, tx.recipient, tx.amount, tx.transaction_id))
        self.block_tree.delete(*self.block_tree.get_children())
        for block in self.chain.blocks:
            self.block_tree.insert("", "end", iid=str(block.index), values=(block.index, block.difficulty, block.nonce, block.hash))

        total_time = self.mining_stats["seconds"]
        total_attempts = self.mining_stats["attempts"]
        rate = total_attempts / total_time if total_time else 0
        self.dash_hashrate.set(f"{rate:,.0f} H/s")
        self.dash_attempts.set(f"{total_attempts:,}")
        self.dash_time.set(f"{self.mining_stats['last_seconds']:.3f} s" if self.mining_stats["blocks"] else "—")
        self.dash_last_hash.set(self.mining_stats["last_hash"])
        self.mining_vars["rate"].set(f"{rate:,.0f} H/s")
        self.mining_vars["attempts"].set(f"{total_attempts:,}")
        self.mining_vars["blocks"].set(str(self.mining_stats["blocks"]))
        self.mining_vars["time"].set(f"{total_time:.2f} s")

    def show_block_details(self, _event=None) -> None:
        selection = self.block_tree.selection()
        if not selection:
            return
        block = self.chain.blocks[int(selection[0])]
        self.block_details.delete("1.0", "end")
        self.block_details.insert("1.0", json.dumps(block.to_dict(), indent=2, ensure_ascii=False))


def main() -> int:
    app = BCCApplication()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
