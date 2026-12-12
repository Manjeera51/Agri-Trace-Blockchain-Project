import hashlib
import json
from datetime import datetime, timezone

class Blockchain:
    """A small educational hash-linked ledger (not a production consensus network)."""

    def __init__(self):
        self.chain = []

    @staticmethod
    def calculate_hash(index, timestamp, data, previous_hash):
        content = json.dumps({
            "index": index,
            "timestamp": timestamp,
            "data": data,
            "previous_hash": previous_hash
        }, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(content).hexdigest()

    def create_genesis_block(self):
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        data = {"message": "Genesis Block"}
        block = {
            "index": 0,
            "timestamp": timestamp,
            "data": data,
            "previous_hash": "0" * 64
        }
        block["hash"] = self.calculate_hash(
            block["index"], block["timestamp"], block["data"], block["previous_hash"]
        )
        self.chain = [block]
        return block

    def add_block(self, data):
        if not self.chain:
            self.create_genesis_block()
        previous = self.chain[-1]
        block = {
            "index": previous["index"] + 1,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "data": data,
            "previous_hash": previous["hash"]
        }
        block["hash"] = self.calculate_hash(
            block["index"], block["timestamp"], block["data"], block["previous_hash"]
        )
        self.chain.append(block)
        return block

    def is_valid(self):
        if not self.chain:
            return False, "Blockchain is empty."
        for i, block in enumerate(self.chain):
            expected = self.calculate_hash(
                block["index"], block["timestamp"], block["data"], block["previous_hash"]
            )
            if block["hash"] != expected:
                return False, f"Block {block['index']} has been modified (hash mismatch)."
            if i == 0:
                if block["previous_hash"] != "0" * 64:
                    return False, "Genesis block previous hash is invalid."
            elif block["previous_hash"] != self.chain[i - 1]["hash"]:
                return False, f"Block {block['index']} is not linked to the previous block."
        return True, "All blocks are valid. No modification detected."
