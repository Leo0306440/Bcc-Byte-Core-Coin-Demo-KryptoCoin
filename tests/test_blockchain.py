import unittest

from bcc.blockchain import Blockchain, DEMO_MINING_REWARD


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

    def test_wallets_receive_unique_demo_addresses(self):
        chain = Blockchain(difficulty=1)
        first = chain.create_wallet()
        second = chain.create_wallet()
        self.assertNotEqual(first.address, second.address)
        self.assertTrue(first.address.startswith("BCC-"))

    def test_mining_reward_and_transfer_update_balances(self):
        chain = Blockchain(difficulty=1)
        alice = chain.create_wallet()
        miner = chain.create_wallet()
        chain.mine_pending_transactions(miner.address)
        self.assertEqual(chain.get_balance(miner.address), DEMO_MINING_REWARD)

        tx = chain.submit_transaction(miner.address, alice.address, 12)
        self.assertEqual(tx.amount, 12)
        self.assertEqual(chain.get_balance(alice.address), 0)
        self.assertEqual(chain.get_available_balance(miner.address), 38)

        chain.mine_pending_transactions(miner.address)
        self.assertEqual(chain.get_balance(alice.address), 12)
        self.assertEqual(chain.get_balance(miner.address), 88)
        self.assertEqual(chain.pending_transactions, [])
        self.assertTrue(chain.validate()[0])

    def test_overspending_is_rejected(self):
        chain = Blockchain(difficulty=1)
        alice = chain.create_wallet()
        bob = chain.create_wallet()
        with self.assertRaisesRegex(ValueError, "insufficient"):
            chain.submit_transaction(alice.address, bob.address, 1)

    def test_invalid_amount_and_address_are_rejected(self):
        chain = Blockchain(difficulty=1)
        alice = chain.create_wallet()
        bob = chain.create_wallet()
        with self.assertRaises(ValueError):
            chain.submit_transaction(alice.address, bob.address, 0)
        with self.assertRaises(ValueError):
            chain.submit_transaction("not-a-wallet", bob.address, 1)

    def test_tampered_transaction_block_is_detected(self):
        chain = Blockchain(difficulty=1)
        miner = chain.create_wallet()
        chain.mine_pending_transactions(miner.address)
        chain.blocks[1].data["reward"]["amount"] = 5000
        self.assertFalse(chain.validate()[0])


if __name__ == "__main__":
    unittest.main()
