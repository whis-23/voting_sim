import hashlib
import json
import time
from smart_contract import VotingSmartContract

def sha256(data):
    """Generate SHA256 hash of data"""
    return hashlib.sha256(data.encode()).hexdigest()

class VoteTransaction:
    def __init__(self, voter_hash, delegate, original_user_id):
        self.voter_hash = voter_hash
        self.delegate = delegate
        self.original_user_id = original_user_id
        self.timestamp = time.time()

    def to_dict(self):
        return {
            'voter_hash': self.voter_hash,
            'delegate': self.delegate,
            'original_user_id': self.original_user_id,
            'timestamp': self.timestamp
        }

    def __str__(self):
        return json.dumps(self.to_dict(), sort_keys=True)

class Block:
    def __init__(self, index, prev_hash, transactions, validator, contract):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = prev_hash
        self.validator = validator
        self.contract_snapshot = json.dumps(list(contract.voted))
        self.hash = self.compute_hash()

    def compute_hash(self):
        """Compute the hash of the block"""
        tx_str = ''.join(str(tx) for tx in self.transactions)
        return sha256(f"{self.index}{self.timestamp}{tx_str}{self.previous_hash}{self.validator}{self.contract_snapshot}")

    def to_dict(self):
        """Convert block to dictionary for display"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'validator': self.validator,
            'hash': self.hash
        }

class Blockchain:
    def __init__(self):
        self.contract = VotingSmartContract()
        self.chain = []
        self.pending_transactions = []
        self.create_genesis_block()

    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = Block(0, '0', [], 'genesis', self.contract)
        self.chain.append(genesis_block)

    def select_validator(self):
        """Select validator using Proof-of-Stake from eligible users who haven't voted"""
        eligible = [uid for uid in self.contract.users if uid not in self.contract.voted]
        if eligible:
            # Simple PoS: select from eligible users (could be enhanced with stake amounts)
            return eligible[0]
        return "default_validator"

    def add_transaction(self, user_id, delegate):
        """Add a new voting transaction to pending transactions"""
        # Validate the vote using smart contract
        can_vote, message = self.contract.can_vote(user_id, delegate)
        if not can_vote:
            raise Exception(message)
        
        # Create transaction with hashed user ID for anonymity
        voter_hash = self.contract.hash_user_id(user_id)
        transaction = VoteTransaction(voter_hash, delegate, user_id)
        self.pending_transactions.append(transaction)
        
        # Mark user as voted
        self.contract.mark_voted(user_id)
        
        return transaction

    def mine_block(self):
        """Mine a new block with pending transactions"""
        if not self.pending_transactions:
            return None
        
        # Select validator using PoS
        validator = self.select_validator()
        
        # Create new block
        new_block = Block(
            len(self.chain),
            self.chain[-1].hash,
            self.pending_transactions.copy(),
            validator,
            self.contract
        )
        
        # Add block to chain
        self.chain.append(new_block)
        
        # Clear pending transactions
        self.pending_transactions = []
        
        return new_block

    def get_chain_status(self):
        """Get current blockchain status"""
        return {
            'chain_length': len(self.chain),
            'pending_transactions': len(self.pending_transactions),
            'total_blocks': len(self.chain),
            'last_block_hash': self.chain[-1].hash if self.chain else None
        }

    def get_all_blocks(self):
        """Get all blocks in the chain"""
        return [block.to_dict() for block in self.chain]

    def get_voting_history(self):
        """Get complete voting history from all blocks"""
        voting_history = []
        for block in self.chain:
            for tx in block.transactions:
                voting_history.append({
                    'block_index': block.index,
                    'delegate': tx.delegate,
                    'voter_hash': tx.voter_hash,
                    'timestamp': tx.timestamp,
                    'validator': block.validator
                })
        return voting_history

    def get_delegate_votes(self):
        """Get vote count for each delegate"""
        delegate_votes = {'D1': 0, 'D2': 0, 'D3': 0, 'D4': 0, 'D5': 0}
        
        for block in self.chain:
            for tx in block.transactions:
                if tx.delegate in delegate_votes:
                    delegate_votes[tx.delegate] += 1
        
        return delegate_votes