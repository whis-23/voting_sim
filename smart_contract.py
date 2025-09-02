import hashlib
import random

class VotingSmartContract:
    def __init__(self):
        # Initialize 100 users with random ages (18-80)
        self.users = {}
        self.voted = set()
        self.delegates = ['D1', 'D2', 'D3', 'D4', 'D5']
        
        # Generate 100 users with random ages
        for i in range(1, 101):
            user_id = f"USER_{i:03d}"
            age = random.randint(18, 80)
            self.users[user_id] = age
    
    def get_user_age(self, user_id):
        """Get user age by user ID"""
        return self.users.get(user_id, 0)
    
    def hash_user_id(self, user_id):
        """Hash the user ID for anonymity"""
        return hashlib.sha256(user_id.encode()).hexdigest()
    
    def can_vote(self, user_id, delegate):
        """Check if user can vote"""
        if user_id not in self.users:
            return False, "User not found"
        
        if self.users[user_id] < 18:
            return False, "User must be 18 or older to vote"
        
        if user_id in self.voted:
            return False, "User has already voted"
        
        if delegate not in self.delegates:
            return False, "Invalid delegate selected"
        
        return True, "Vote is valid"
    
    def mark_voted(self, user_id):
        """Mark user as having voted"""
        self.voted.add(user_id)
    
    def get_voting_stats(self):
        """Get current voting statistics"""
        total_users = len(self.users)
        eligible_users = len([uid for uid in self.users if self.users[uid] >= 18])
        voted_count = len(self.voted)
        remaining_votes = eligible_users - voted_count
        
        delegate_votes = {delegate: 0 for delegate in self.delegates}
        
        return {
            'total_users': total_users,
            'eligible_users': eligible_users,
            'voted_count': voted_count,
            'remaining_votes': remaining_votes,
            'delegate_votes': delegate_votes
        }
    
    def get_all_users(self):
        """Get all users with their ages"""
        return self.users.copy()
    
    def get_voted_users(self):
        """Get list of users who have voted"""
        return list(self.voted)