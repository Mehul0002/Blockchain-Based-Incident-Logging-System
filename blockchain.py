import hashlib
import json
import time
from datetime import datetime

class Block:
    def __init__(self, index, timestamp, data, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        # Calculate SHA256 hash of the block's contents
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def mine_block(self, difficulty):
        # Proof-of-work: find a nonce such that the hash starts with 'difficulty' number of zeros
        while self.hash[:difficulty] != '0' * difficulty:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Block mined: {self.hash}")

class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.load_chain()

    def create_genesis_block(self):
        # Create the first block in the chain
        return Block(0, time.time(), "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, new_block):
        new_block.previous_hash = self.get_latest_block().hash
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)
        self.save_chain()

    def is_chain_valid(self):
        # Verify the entire chain
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            # Recalculate hash and check if it matches
            if current_block.hash != current_block.calculate_hash():
                return False

            # Check if previous hash matches
            if current_block.previous_hash != previous_block.hash:
                return False

        return True

    def save_chain(self):
        # Save the blockchain to a JSON file
        with open('chain.json', 'w') as f:
            chain_data = []
            for block in self.chain:
                chain_data.append({
                    "index": block.index,
                    "timestamp": block.timestamp,
                    "data": block.data,
                    "previous_hash": block.previous_hash,
                    "nonce": block.nonce,
                    "hash": block.hash
                })
            json.dump(chain_data, f, indent=4)

    def load_chain(self):
        # Load the blockchain from a JSON file
        try:
            with open('chain.json', 'r') as f:
                chain_data = json.load(f)
                self.chain = []
                for block_data in chain_data:
                    block = Block(
                        block_data['index'],
                        block_data['timestamp'],
                        block_data['data'],
                        block_data['previous_hash'],
                        block_data['nonce']
                    )
                    block.hash = block_data['hash']
                    self.chain.append(block)
        except FileNotFoundError:
            # If no chain.json exists, create genesis block
            self.chain = [self.create_genesis_block()]
            self.save_chain()

    def verify_blockchain(self):
        # Return validation status and details
        is_valid = self.is_chain_valid()
        if is_valid:
            return True, "Blockchain is valid"
        else:
            # Find the first invalid block
            for i in range(1, len(self.chain)):
                current_block = self.chain[i]
                previous_block = self.chain[i-1]
                if current_block.hash != current_block.calculate_hash() or current_block.previous_hash != previous_block.hash:
                    return False, f"Tampering detected at block {i}"
            return False, "Unknown tampering detected"
