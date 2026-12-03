"""Tkinter desktop interface for the local BCC learning application."""
from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from .blockchain import Blockchain
from .storage import load_state, save_state
from .wallet import Wallet

APP_TITLE = "BCC – ByteCore Coin | Local Learning Lab"
SAVE_PATH = Path.home() / ".bcc_bytecore_demo" / "bcc_demo_data.json"


class BCCApplication(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1080x720")
        self.minsize(850, 580)
        self.configure(bg="#101820")
        self.chain = Blockchain(difficulty=3)
        self.wallets: list[Wallet] = []
        self._load_existing_state()
        self._build_ui()
        self.refresh_all()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_existing_state(self) -> None:
        if SAVE_PATH.exists():
            try:
                self.chain, self.wallets = load_state(SAVE_PATH)
            except Exception as exc:
                messagebox.showwarning(
                    "Save file could not be loaded",
                    f"The local save file was not loaded. A fresh demo chain will be used.\n\n{exc}\n\nFile: {SAVE_PATH}",
                )

    def _save(self) -> None:
        save_state(SAVE_PATH, self.chain, self.wallets)

    def _on_close(self) -> None:
        try:
            self._save()
        except OSError as exc:
            if not messagebox.askyesno("Save failed", f"Could not save local demo data:\n{exc}\n\nClose without saving?"):
                return
        self.destroy()

    def _build_ui(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#101820")
        style.configure("TLabel", background="#101820", foreground="#e8eef2", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), foreground="#7dd3fc")
        style.configure("Sub.TLabel", foreground="#aab8c2")
        style.configure("TButton", padding=7)
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        header = ttk.Frame(self, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="BCC – ByteCore Coin", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="LOKALES LERNPROJEKT · KEIN ECHTES GELD · KEINE ECHTEN WALLET-SCHLÜSSEL",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        self.dashboard_tab = ttk.Frame(self.notebook, padding=16)
        self.wallet_tab = ttk.Frame(self.notebook, padding=16)
        self.transaction_tab = ttk.Frame(self.notebook, padding=16)
        self.explorer_tab = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.wallet_tab, text="Wallets")
        self.notebook.add(self.transaction_tab, text="Transactions")
        self.notebook.add(self.explorer_tab, text="Blockchain Explorer")
        self._build_dashboard()
        self._build_wallets()
        self._build_transactions()
        self._build_explorer()

        footer = ttk.Frame(self, padding=(16, 8))
        footer.pack(fill="x")
        self.status_var = tk.StringVar(value="Ready – local demo mode")
        ttk.Label(footer, textvariable=self.status_var, style="Sub.TLabel").pack(side="left", fill="x", expand=True)
        ttk.Button(footer, text="Save now", command=self.save_now).pack(side="right")

    def _build_dashboard(self) -> None:
        tab = self.dashboard_tab
        ttk.Label(tab, text="Network overview", style="Header.TLabel").pack(anchor="w", pady=(0, 12))
        cards = ttk.Frame(tab)
        cards.pack(fill="x")
        self.metric_vars: dict[str, tk.StringVar] = {}
        for key, label in (("blocks", "Blocks"), ("wallets", "Demo wallets"), ("pending", "Pending transfers"), ("difficulty", "Difficulty")):
            card = ttk.LabelFrame(cards, text=label, padding=14)
            card.pack(side="left", fill="both", expand=True, padx=(0, 8))
            var = tk.StringVar(value="0")
            self.metric_vars[key] = var
            ttk.Label(card, textvariable=var, font=("Segoe UI", 22, "bold"), foreground="#7dd3fc").pack()
        actions = ttk.LabelFrame(tab, text="Mining controls", padding=14)
        actions.pack(fill="x", pady=18)
        ttk.Label(actions, text="Choose a demo wallet to receive the fixed mining reward of 50 BCC.").pack(anchor="w", pady=(0, 8))
        self.miner_var = tk.StringVar()
        self.miner_combo = ttk.Combobox(actions, textvariable=self.miner_var, state="readonly", width=55)
        self.miner_combo.pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Create wallet", command=self.create_wallet).pack(side="left", padx=4)
        ttk.Button(actions, text="Mine block + reward", command=self.mine).pack(side="left", padx=4)
        validation = ttk.LabelFrame(tab, text="Blockchain validation", padding=14)
        validation.pack(fill="x")
        self.validation_var = tk.StringVar()
        ttk.Label(validation, textvariable=self.validation_var, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ttk.Label(tab, text=f"Local save file: {SAVE_PATH}", style="Sub.TLabel", wraplength=900).pack(anchor="w", pady=(18, 0))

    def _build_wallets(self) -> None:
        tab = self.wallet_tab
        top = ttk.Frame(tab)
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Demo wallets", style="Header.TLabel").pack(side="left")
        ttk.Button(top, text="Create demo wallet", command=self.create_wallet).pack(side="right")
        self.wallet_tree = ttk.Treeview(tab, columns=("address", "confirmed", "available"), show="headings")
        for col, title, width in (("address", "Demo address", 520), ("confirmed", "Confirmed BCC", 130), ("available", "Available BCC", 130)):
            self.wallet_tree.heading(col, text=title)
            self.wallet_tree.column(col, width=width, anchor="w" if col == "address" else "center")
        self.wallet_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="Addresses are random demo identifiers, not cryptographic wallets.", style="Sub.TLabel").pack(anchor="w", pady=(10, 0))

    def _build_transactions(self) -> None:
        tab = self.transaction_tab
        ttk.Label(tab, text="Create demo transfer", style="Header.TLabel").pack(anchor="w", pady=(0, 12))
        form = ttk.LabelFrame(tab, text="Transfer details", padding=14)
        form.pack(fill="x")
        self.sender_var = tk.StringVar()
        self.recipient_var = tk.StringVar()
        self.amount_var = tk.StringVar(value="10")
        ttk.Label(form, text="Sender").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.sender_combo = ttk.Combobox(form, textvariable=self.sender_var, state="readonly", width=55)
        self.sender_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        ttk.Label(form, text="Recipient").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.recipient_combo = ttk.Combobox(form, textvariable=self.recipient_var, state="readonly", width=55)
        self.recipient_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        ttk.Label(form, text="Amount (whole demo BCC)").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(form, textvariable=self.amount_var, width=15).grid(row=2, column=1, sticky="w", padx=5, pady=5)
        ttk.Button(form, text="Queue transaction", command=self.send_transaction).grid(row=3, column=1, sticky="w", padx=5, pady=8)
        form.columnconfigure(1, weight=1)
        ttk.Label(tab, text="Pending transactions", style="Header.TLabel").pack(anchor="w", pady=(18, 8))
        self.pending_tree = ttk.Treeview(tab, columns=("sender", "recipient", "amount", "id"), show="headings", height=8)
        for col, title, width in (("sender", "Sender", 260), ("recipient", "Recipient", 260), ("amount", "Amount", 90), ("id", "Transaction ID", 300)):
            self.pending_tree.heading(col, text=title)
            self.pending_tree.column(col, width=width, anchor="w")
        self.pending_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="Queued transfers do not change confirmed balances until a block is mined.", style="Sub.TLabel").pack(anchor="w", pady=(8, 0))

    def _build_explorer(self) -> None:
        tab = self.explorer_tab
        ttk.Label(tab, text="Local blockchain explorer", style="Header.TLabel").pack(anchor="w", pady=(0, 10))
        self.block_tree = ttk.Treeview(tab, columns=("index", "difficulty", "nonce", "hash"), show="headings", height=9)
        for col, title, width in (("index", "Block", 70), ("difficulty", "Difficulty", 90), ("nonce", "Nonce", 100), ("hash", "SHA-256 hash", 650)):
            self.block_tree.heading(col, text=title)
            self.block_tree.column(col, width=width, anchor="w")
        self.block_tree.pack(fill="both", expand=True)
        ttk.Label(tab, text="Select a block to inspect its complete data.", style="Sub.TLabel").pack(anchor="w", pady=(8, 4))
        self.block_details = tk.Text(tab, height=10, wrap="word", bg="#17232d", fg="#e8eef2", insertbackground="white")
        self.block_details.pack(fill="both", expand=True)
        self.block_tree.bind("<<TreeviewSelect>>", self.show_block_details)

    def create_wallet(self) -> None:
        wallet = self.chain.create_wallet()
        self.wallets.append(wallet)
        self._after_change(f"Created demo wallet {wallet.address}")

    def mine(self) -> None:
        address = self.miner_var.get()
        if not address:
            messagebox.showinfo("Create a wallet first", "Create a demo wallet and select it as the miner.")
            return
        self.status_var.set("Mining a local demonstration block…")
        self.update_idletasks()
        try:
            block = self.chain.mine_pending_transactions(address)
            self._after_change(f"Mined block #{block.index}; 50 demo BCC reward credited.")
        except Exception as exc:
            messagebox.showerror("Mining failed", str(exc))

    def send_transaction(self) -> None:
        try:
            amount = int(self.amount_var.get().strip())
            tx = self.chain.submit_transaction(self.sender_var.get(), self.recipient_var.get(), amount)
            self._after_change(f"Queued demo transaction {tx.transaction_id}")
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Transaction rejected", str(exc))

    def save_now(self) -> None:
        try:
            self._save()
            self.status_var.set(f"Saved locally: {SAVE_PATH}")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

    def _save(self) -> None:
        save_state(SAVE_PATH, self.chain, self.wallets)

    def _on_close(self) -> None:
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
            messagebox.showerror("Save failed", f"Your change is in memory but could not be saved:\n{exc}")
        self.status_var.set(message)
        self.refresh_all()

    def refresh_all(self) -> None:
        valid, reason = self.chain.validate()
        self.metric_vars["blocks"].set(str(len(self.chain.blocks)))
        self.metric_vars["wallets"].set(str(len(self.wallets)))
        self.metric_vars["pending"].set(str(len(self.chain.pending_transactions)))
        self.metric_vars["difficulty"].set(str(self.chain.difficulty))
        self.validation_var.set(("VALID · " if valid else "INVALID · ") + reason)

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

    def show_block_details(self, _event=None) -> None:
        selection = self.block_tree.selection()
        if not selection:
            return
        import json
        block = self.chain.blocks[int(selection[0])]
        self.block_details.delete("1.0", "end")
        self.block_details.insert("1.0", json.dumps(block.to_dict(), indent=2, ensure_ascii=False))


def main() -> int:
    app = BCCApplication()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
