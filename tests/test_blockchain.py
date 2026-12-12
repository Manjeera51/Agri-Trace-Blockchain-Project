import unittest
from blockchain import Blockchain

class BlockchainTests(unittest.TestCase):
    def test_new_block_and_valid_chain(self):
        ledger = Blockchain()
        ledger.create_genesis_block()
        ledger.add_block({"product": "Tomato"})
        self.assertTrue(ledger.is_valid()[0])

    def test_tampering_is_detected(self):
        ledger = Blockchain()
        ledger.create_genesis_block()
        ledger.add_block({"product": "Tomato"})
        ledger.chain[1]["data"]["product"] = "Changed"
        self.assertFalse(ledger.is_valid()[0])

if __name__ == "__main__":
    unittest.main()
