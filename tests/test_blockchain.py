import unittest

from bcc.blockchain import Blockchain


class BlockchainTests(unittest.TestCase):
    def test_new_chain_contains_valid_genesis_block(self):
        chain = Blockchain(difficulty=1)
        self.assertEqual(len(chain.blocks), 1)
        self.assertEqual(chain.blocks[0].index, 0)
        self.assertEqual(chain.validate(), (True, "Blockchain is valid."))

    def test_mining_adds_valid_linked_block(self):
        chain = Blockchain(difficulty=1)
        block = chain.mine_block({"type": "test", "amount": 12})

        self.assertEqual(block.index, 1)
        self.assertEqual(block.previous_hash, chain.blocks[0].hash)
        self.assertTrue(block.has_valid_proof())
        self.assertTrue(chain.validate()[0])

    def test_data_tampering_is_detected(self):
        chain = Blockchain(difficulty=1)
        chain.mine_block({"type": "test", "amount": 12})
        chain.blocks[1].data["amount"] = 999

        valid, reason = chain.validate()
        self.assertFalse(valid)
        self.assertIn("invalid hash or proof", reason)

    def test_link_tampering_is_detected(self):
        chain = Blockchain(difficulty=1)
        chain.mine_block({"type": "test"})
        chain.mine_block({"type": "test"})
        chain.blocks[2].previous_hash = "f" * 64

        valid, reason = chain.validate()
        self.assertFalse(valid)
        self.assertIn("previous-hash link", reason)

    def test_invalid_difficulty_is_rejected(self):
        with self.assertRaises(ValueError):
            Blockchain(difficulty=7)

    def test_non_dictionary_data_is_rejected(self):
        chain = Blockchain(difficulty=1)
        with self.assertRaises(TypeError):
            chain.mine_block(["not", "a", "dictionary"])


if __name__ == "__main__":
    unittest.main()
