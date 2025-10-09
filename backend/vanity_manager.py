import asyncio
import subprocess
import os
from typing import Dict, List, Optional
from datetime import datetime
import hashlib
import random

class VanityManager:
    """Manager for VanitySearch operations"""
    
    def __init__(self):
        self.searches: Dict[str, Dict] = {}
        self.vanitysearch_path = os.getenv("VANITYSEARCH_PATH", "/app/vanitysearch/vanitysearch")
    
    async def start_search(
        self,
        user_id: int,
        prefix: str,
        puzzle_number: Optional[int] = None,
        case_sensitive: bool = False
    ) -> str:
        """Start a vanity address search"""
        
        search_id = f"search_{hashlib.md5(f'{prefix}{datetime.now()}'.encode()).hexdigest()[:8]}"
        
        search_data = {
            'search_id': search_id,
            'user_id': user_id,
            'prefix': prefix,
            'puzzle_number': puzzle_number,
            'case_sensitive': case_sensitive,
            'status': 'searching',
            'started_at': datetime.now().isoformat(),
            'addresses_checked': 0,
            'results': []
        }
        
        self.searches[search_id] = search_data
        
        # Start search task
        asyncio.create_task(self._run_vanity_search(search_id))
        
        return search_id
    
    async def _run_vanity_search(self, search_id: str):
        """Run vanity search (simulated for demo)"""
        
        search = self.searches[search_id]
        prefix = search['prefix']
        
        # Build command for actual VanitySearch
        cmd = [
            self.vanitysearch_path,
            "-t", "4",  # threads
            "-gpu",
            "-o", f"/tmp/vanity_{search_id}.txt",
            prefix
        ]
        
        if not search['case_sensitive']:
            cmd.append("-i")  # case insensitive
        
        # Simulate search progress
        for i in range(100):
            if search['status'] != 'searching':
                break
            
            search['addresses_checked'] += random.randint(1000000, 10000000)
            
            # Simulate finding an address (rare)
            if random.random() < 0.01:  # 1% chance per iteration
                result = {
                    'address': f"1{prefix}{hashlib.md5(str(random.random()).encode()).hexdigest()[:20]}",
                    'private_key': hex(random.randint(0, 2**256))[2:].upper().zfill(64),
                    'public_key': hex(random.randint(0, 2**256))[2:].upper().zfill(130),
                    'found_at': datetime.now().isoformat()
                }
                
                search['results'].append(result)
                search['status'] = 'found'
                search['completed_at'] = datetime.now().isoformat()
                break
            
            await asyncio.sleep(1)
        
        if search['status'] == 'searching':
            search['status'] = 'timeout'
            search['completed_at'] = datetime.now().isoformat()
    
    async def get_results(self, search_id: str, user_id: int) -> Dict:
        """Get vanity search results"""
        
        if search_id not in self.searches:
            raise ValueError(f"Search {search_id} not found")
        
        search = self.searches[search_id]
        
        if search['user_id'] != user_id:
            raise PermissionError("Not authorized to view this search")
        
        return search
    
    async def stop_search(self, search_id: str, user_id: int):
        """Stop a running search"""
        
        if search_id not in self.searches:
            raise ValueError(f"Search {search_id} not found")
        
        search = self.searches[search_id]
        
        if search['user_id'] != user_id:
            raise PermissionError("Not authorized to stop this search")
        
        search['status'] = 'stopped'
        search['stopped_at'] = datetime.now().isoformat()
