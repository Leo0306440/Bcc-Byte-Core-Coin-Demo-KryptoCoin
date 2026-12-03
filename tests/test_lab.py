import unittest

from bcc.blockchain import Blockchain
from bcc.lab import tamper_latest_block, verify_original_unchanged


class LaboratoryTests(unittest.TestCase):
    def setUp(self):
        self.chain = Blockchain(difficulty=1)
        self.miner = self.chain.create_wallet()
        self.chain.mine_pending_transactions(self.miner.address)

    def test_data_tampering_invalidates_disposable_copy_only(self):
        before = self.chain.to_dict()
        result = tamper_latest_block(self.chain, "data")
        self.assertTrue(result.original_valid)
        self.assertFalse(result.valid)
        self.assertTrue(result.original_unchanged)
        self.assertTrue(verify_original_unchanged(before, self.chain))
        self.assertTrue(self.chain.validate()[0])

    def test_nonce_tampering_invalidates_disposable_copy_only(self):
        before = self.chain.to_dict()
        result = tamper_latest_block(self.chain, "nonce")
        self.assertFalse(result.valid)
        self.assertTrue(result.original_unchanged)
        self.assertEqual(self.chain.to_dict(), before)

    def test_hash_tampering_invalidates_disposable_copy_only(self):
        result = tamper_latest_block(self.chain, "hash")
        self.assertFalse(result.valid)
        self.assertTrue(result.original_unchanged)
        self.assertTrue(self.chain.validate()[0])

    def test_experiment_requires_a_mined_block(self):
        empty_chain = Blockchain(difficulty=1)
        result = tamper_latest_block(empty_chain)
        self.assertIn("No mined block", result.experiment)
        self.assertTrue(result.valid)
        self.assertTrue(result.original_unchanged)

    def test_unknown_experiment_field_is_rejected(self):
        with self.assertRaises(ValueError):
            tamper_latest_block(self.chain, "unknown")


if __name__ == "__main__":
    unittest.main()
