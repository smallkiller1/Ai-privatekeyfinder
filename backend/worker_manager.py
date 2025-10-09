import asyncio
import subprocess
import os
from typing import Dict, List, Optional
from datetime import datetime
import hashlib
import random

class WorkerManager:
    """Manager for BitCrack and VanitySearch worker processes"""
    
    def __init__(self):
        self.workers: Dict[str, Dict] = {}
        self.processes: Dict[str, subprocess.Popen] = {}
        self.bitcrack_path = os.getenv("BITCRACK_PATH", "/app/bitcrack/cuBitCrack")
        self.vanitysearch_path = os.getenv("VANITYSEARCH_PATH", "/app/vanitysearch/vanitysearch")
    
    async def create_worker(
        self, 
        user_id: int, 
        worker_name: str, 
        puzzle_number: int,
        gpu_index: int = 0,
        custom_range: Optional[str] = None
    ) -> str:
        """Create a new worker instance"""
        
        worker_id = f"worker_{user_id}_{hashlib.md5(f'{worker_name}{datetime.now()}'.encode()).hexdigest()[:8]}"
        
        # Get target address for puzzle
        target_address = self._get_puzzle_address(puzzle_number)
        
        # Determine range
        if custom_range:
            start_range, end_range = custom_range.split(':')
        else:
            # Request from pool
            start_range, end_range = await self._request_pool_range(puzzle_number)
        
        worker_data = {
            'worker_id': worker_id,
            'user_id': user_id,
            'worker_name': worker_name,
            'puzzle_number': puzzle_number,
            'target_address': target_address,
            'start_range': start_range,
            'end_range': end_range,
            'gpu_index': gpu_index,
            'status': 'created',
            'created_at': datetime.now().isoformat(),
            'hash_rate': 0,
            'progress': 0,
            'keys_checked': 0
        }
        
        self.workers[worker_id] = worker_data
        
        return worker_id
    
    async def control_worker(self, worker_id: str, action: str, user_id: int) -> Dict:
        """Control worker (start/stop/pause/resume)"""
        
        if worker_id not in self.workers:
            raise ValueError(f"Worker {worker_id} not found")
        
        worker = self.workers[worker_id]
        
        if worker['user_id'] != user_id:
            raise PermissionError("Not authorized to control this worker")
        
        if action == "start":
            return await self._start_worker(worker_id)
        elif action == "stop":
            return await self._stop_worker(worker_id)
        elif action == "pause":
            return await self._pause_worker(worker_id)
        elif action == "resume":
            return await self._resume_worker(worker_id)
        else:
            raise ValueError(f"Invalid action: {action}")
    
    async def _start_worker(self, worker_id: str) -> Dict:
        """Start BitCrack worker process"""
        
        worker = self.workers[worker_id]
        
        # Build command
        cmd = [
            self.bitcrack_path,
            "-d", str(worker['gpu_index']),
            "-o", f"/tmp/found_{worker_id}.txt",
            "--keyspace", f"{worker['start_range']}:{worker['end_range']}",
            worker['target_address']
        ]
        
        # Start process (in production, this would actually run)
        # For demo, we'll simulate
        worker['status'] = 'running'
        worker['started_at'] = datetime.now().isoformat()
        
        # Simulate process
        asyncio.create_task(self._simulate_worker_progress(worker_id))
        
        return {
            "status": "started",
            "command": " ".join(cmd),
            "pid": random.randint(10000, 99999)
        }
    
    async def _simulate_worker_progress(self, worker_id: str):
        """Simulate worker progress for demo"""
        
        while worker_id in self.workers and self.workers[worker_id]['status'] == 'running':
            worker = self.workers[worker_id]
            
            # Update progress
            worker['progress'] = min(worker['progress'] + random.uniform(0.5, 2.0), 100)
            worker['hash_rate'] = random.uniform(2000000, 8000000)
            worker['keys_checked'] += random.randint(1000000, 10000000)
            
            # Check if complete
            if worker['progress'] >= 100:
                worker['status'] = 'completed'
                worker['completed_at'] = datetime.now().isoformat()
                break
            
            await asyncio.sleep(5)
    
    async def _stop_worker(self, worker_id: str) -> Dict:
        """Stop worker process"""
        
        if worker_id in self.processes:
            self.processes[worker_id].terminate()
            del self.processes[worker_id]
        
        self.workers[worker_id]['status'] = 'stopped'
        self.workers[worker_id]['stopped_at'] = datetime.now().isoformat()
        
        return {"status": "stopped"}
    
    async def _pause_worker(self, worker_id: str) -> Dict:
        """Pause worker"""
        self.workers[worker_id]['status'] = 'paused'
        return {"status": "paused"}
    
    async def _resume_worker(self, worker_id: str) -> Dict:
        """Resume worker"""
        self.workers[worker_id]['status'] = 'running'
        asyncio.create_task(self._simulate_worker_progress(worker_id))
        return {"status": "resumed"}
    
    async def get_user_workers(self, user_id: int) -> List[Dict]:
        """Get all workers for a user"""
        return [w for w in self.workers.values() if w['user_id'] == user_id]
    
    async def get_worker_status(self, worker_id: str, user_id: int) -> Dict:
        """Get detailed worker status"""
        
        if worker_id not in self.workers:
            raise ValueError(f"Worker {worker_id} not found")
        
        worker = self.workers[worker_id]
        
        if worker['user_id'] != user_id:
            raise PermissionError("Not authorized to view this worker")
        
        return worker
    
    def _get_puzzle_address(self, puzzle_number: int) -> str:
        """Get target address for puzzle"""
        puzzles = {
            66: "13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so",
            68: "13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so",
            69: "1BY8GQbnueYofwSuFAT3USAhGjPrkxDdW9",
            72: "1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ"
        }
        return puzzles.get(puzzle_number, "Unknown")
    
    async def _request_pool_range(self, puzzle_number: int) -> tuple:
        """Request a range from the pool"""
        # Simulate pool range request
        start = hex(random.randint(0, 2**puzzle_number))[2:].upper().zfill(17)
        end = hex(int(start, 16) + 2**32)[2:].upper().zfill(17)
        return (start, end)
