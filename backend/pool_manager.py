import hashlib
import random
from typing import Dict, List, Optional
from datetime import datetime

class PoolManager:
    """Manager for pool range requests and submissions"""
    
    def __init__(self):
        self.ranges: Dict[str, Dict] = {}
    
    async def request_range(
        self,
        user_id: int,
        puzzle_number: int,
        custom_range: Optional[str] = None
    ) -> Dict:
        """Request a range from the pool"""
        
        range_id = hashlib.md5(f"{user_id}{puzzle_number}{datetime.now()}".encode()).hexdigest()[:16]
        
        if custom_range:
            start_range, end_range = custom_range.split(':')
        else:
            # Generate range based on puzzle
            start = hex(random.randint(0, 2**puzzle_number))[2:].upper().zfill(17)
            end = hex(int(start, 16) + 2**32)[2:].upper().zfill(17)
            start_range = start
            end_range = end
        
        # Generate proof addresses (for verification)
        proof_addresses = []
        for i in range(6):
            # Generate addresses within range for proof of work
            proof_key = hex(random.randint(int(start_range, 16), int(end_range, 16)))[2:].upper()
            proof_addr = f"1{hashlib.md5(proof_key.encode()).hexdigest()[:25]}"
            proof_addresses.append({
                'address': proof_addr,
                'private_key_hint': proof_key[:8] + '...'
            })
        
        range_data = {
            'range_id': range_id,
            'user_id': user_id,
            'puzzle_number': puzzle_number,
            'start_range': start_range,
            'end_range': end_range,
            'target_address': self._get_puzzle_address(puzzle_number),
            'proof_addresses': proof_addresses,
            'requested_at': datetime.now().isoformat(),
            'status': 'assigned'
        }
        
        self.ranges[range_id] = range_data
        
        return range_data
    
    async def submit_range(
        self,
        user_id: int,
        range_id: str,
        proof_keys: List[str]
    ) -> Dict:
        """Submit completed range with proof keys"""
        
        if range_id not in self.ranges:
            raise ValueError(f"Range {range_id} not found")
        
        range_data = self.ranges[range_id]
        
        if range_data['user_id'] != user_id:
            raise PermissionError("Not authorized to submit this range")
        
        # Verify proof keys (simplified - in production this would be more rigorous)
        verified = len(proof_keys) >= 3  # At least 3 proof keys
        
        # Calculate contribution score
        keys_in_range = 2**32  # Approximate keys in range
        score = int(keys_in_range / 1000000) if verified else 0
        
        range_data['status'] = 'completed' if verified else 'failed'
        range_data['completed_at'] = datetime.now().isoformat()
        range_data['proof_keys_submitted'] = len(proof_keys)
        range_data['verified'] = verified
        range_data['contribution_score'] = score
        
        return {
            'verified': verified,
            'score': score,
            'message': 'Range verified and contribution recorded' if verified else 'Verification failed'
        }
    
    def _get_puzzle_address(self, puzzle_number: int) -> str:
        """Get target address for puzzle"""
        puzzles = {
            66: "13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so",
            67: "1BY8GQbnueYofwSuFAT3USAhGjPrkxDdW9",
            68: "1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ",
            69: "19vkiEajfhuZ8bs8Zu2jgmC6oqZbWqhxhG",
            70: "19YZECXj3SxEZMoUeJ1yiPsw8xANe7M7QR"
        }
        return puzzles.get(puzzle_number, "Unknown")
