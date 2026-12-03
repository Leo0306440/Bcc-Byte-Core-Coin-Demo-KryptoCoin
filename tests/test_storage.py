import tempfile
import unittest
from pathlib import Path

from bcc.blockchain import Blockchain
from bcc.storage import load_state, save_state


class StorageTests(unittest.TestCase):
    def test_round_trip_preserves_chain_wallets_and_pending_transactions(self):
        chain = Blockchain(difficulty=1)
        alice = chain.create_wallet()
        miner = chain.create_wallet()
        chain.mine_pending_transactions(miner.address)
        chain.submit_transaction(miner.address, alice.address, 7)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.json"
            save_state(path, chain, [alice, miner])
            loaded_chain, loaded_wallets = load_state(path)

        self.assertEqual([w.address for w in loaded_wallets], [alice.address, miner.address])
        self.assertEqual(len(loaded_chain.blocks), 2)
        self.assertEqual(len(loaded_chain.pending_transactions), 1)
        self.assertEqual(loaded_chain.get_balance(miner.address), 50)
        self.assertEqual(loaded_chain.get_available_balance(miner.address), 43)
        self.assertTrue(loaded_chain.validate()[0])

    def test_tampered_saved_chain_is_rejected(self):
        chain = Blockchain(difficulty=1)
        miner = chain.create_wallet()
        chain.mine_pending_transactions(miner.address)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.json"
            save_state(path, chain, [miner])
            content = path.read_text(encoding="utf-8").replace('"amount": 50', '"amount": 500')
            path.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "failed validation"):
                load_state(path)

    def test_unknown_save_format_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.json"
            path.write_text('{"format_version": 999}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported"):
                load_state(path)


if __name__ == "__main__":
    unittest.main()
