import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import hashlib

class CloudCoordinator:
    """Coordinates distributed cloud GPU workers for search operations"""
    
    def __init__(self):
        self.workers: Dict[str, Dict] = {}
        self.search_tasks: Dict[str, Dict] = {}
        self.results_queue: List[Dict] = []
    
    async def deploy_worker(
        self,
        gpu_type: str,
        region: str,
        user_id: int
    ) -> str:
        """Deploy a new cloud GPU worker"""
        
        worker_id = hashlib.md5(f"{gpu_type}{region}{datetime.now()}".encode()).hexdigest()[:12]
        
        hash_rates = {
            "NVIDIA RTX 4090": 8000000000,  # 8 GH/s
            "NVIDIA RTX 3090": 5500000000,  # 5.5 GH/s
            "NVIDIA A100": 6500000000,      # 6.5 GH/s
            "NVIDIA H100": 12000000000      # 12 GH/s
        }
        
        worker = {
            'worker_id': worker_id,
            'user_id': user_id,
            'gpu_type': gpu_type,
            'region': region,
            'status': 'initializing',
            'hash_rate': hash_rates.get(gpu_type, 5000000000),
            'deployed_at': datetime.now().isoformat(),
            'cost_per_hour': 0.50,
            'addresses_checked': 0
        }
        
        self.workers[worker_id] = worker
        
        # Simulate initialization delay
        await asyncio.sleep(2)
        
        worker['status'] = 'active'
        
        return worker_id
    
    async def assign_search_task(
        self,
        search_id: str,
        prefix: str,
        worker_ids: List[str],
        case_sensitive: bool = False
    ) -> Dict:
        """Assign vanity search task to multiple workers"""
        
        task = {
            'search_id': search_id,
            'prefix': prefix,
            'case_sensitive': case_sensitive,
            'worker_ids': worker_ids,
            'status': 'searching',
            'started_at': datetime.now().isoformat(),
            'total_addresses_checked': 0,
            'results': []
        }
        
        self.search_tasks[search_id] = task
        
        # Distribute work across workers
        for worker_id in worker_ids:
            if worker_id in self.workers:
                asyncio.create_task(self._worker_search(worker_id, search_id, prefix, case_sensitive))
        
        return task
    
    async def _worker_search(
        self,
        worker_id: str,
        search_id: str,
        prefix: str,
        case_sensitive: bool
    ):
        """Run search on a specific worker"""
        
        worker = self.workers.get(worker_id)
        if not worker or worker['status'] != 'active':
            return
        
        task = self.search_tasks.get(search_id)
        if not task:
            return
        
        # Simulate search progress
        while task['status'] == 'searching' and worker['status'] == 'active':
            # Increment addresses checked
            addresses_per_iteration = int(worker['hash_rate'] / 10)  # 0.1 second intervals
            worker['addresses_checked'] += addresses_per_iteration
            task['total_addresses_checked'] += addresses_per_iteration
            
            # Simulate finding an address (very rare)
            if worker['addresses_checked'] % 1000000 == 0:  # Check every million
                import random
                if random.random() < 0.001:  # 0.1% chance
                    result = {
                        'address': f"1{prefix}{hashlib.md5(str(datetime.now()).encode()).hexdigest()[:20]}",
                        'private_key': hashlib.sha256(str(datetime.now()).encode()).hexdigest(),
                        'public_key': hashlib.sha256(str(datetime.now()).encode()).hexdigest() + hashlib.sha256(str(datetime.now()).encode()).hexdigest(),
                        'found_by': worker_id,
                        'found_at': datetime.now().isoformat()
                    }
                    
                    task['results'].append(result)
                    task['status'] = 'completed'
                    self.results_queue.append(result)
                    break
            
            await asyncio.sleep(0.1)
    
    async def get_worker_status(self, worker_id: str) -> Optional[Dict]:
        """Get status of a specific worker"""
        return self.workers.get(worker_id)
    
    async def get_all_workers(self, user_id: int) -> List[Dict]:
        """Get all workers for a user"""
        return [w for w in self.workers.values() if w['user_id'] == user_id]
    
    async def stop_worker(self, worker_id: str) -> bool:
        """Stop a cloud worker"""
        if worker_id in self.workers:
            self.workers[worker_id]['status'] = 'stopped'
            return True
        return False
    
    async def get_search_status(self, search_id: str) -> Optional[Dict]:
        """Get status of a search task"""
        return self.search_tasks.get(search_id)
    
    async def stop_search(self, search_id: str) -> bool:
        """Stop a search task"""
        if search_id in self.search_tasks:
            self.search_tasks[search_id]['status'] = 'stopped'
            return True
        return False
    
    def calculate_cost(self, worker_id: str) -> float:
        """Calculate total cost for a worker"""
        worker = self.workers.get(worker_id)
        if not worker:
            return 0.0
        
        deployed_at = datetime.fromisoformat(worker['deployed_at'])
        hours_running = (datetime.now() - deployed_at).total_seconds() / 3600
        
        return hours_running * worker['cost_per_hour']
