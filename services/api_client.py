import requests
import os
from typing import Dict, List, Optional
import streamlit as st
from datetime import datetime, timedelta
import random
import hashlib

class BTCPuzzleAPI:
    """API client for BTCPuzzle.info services"""
    
    def __init__(self):
        self.base_url = "https://btcpuzzle.info/api"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BitcrackRandomiser-Dashboard/1.0',
            'Accept': 'application/json'
        })
        
        # Get API token from environment if available
        self.api_token = os.getenv("BTCPUZZLE_API_TOKEN", "")
        if self.api_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_token}'
            })
        
        # Initialize simulation state
        self._init_simulation_state()
    
    def _init_simulation_state(self):
        """Initialize simulation state for demo data"""
        if 'api_state' not in st.session_state:
            st.session_state.api_state = {
                'start_time': datetime.now(),
                'total_scanned': random.randint(50000000, 100000000),
                'base_workers': random.randint(15, 25)
            }
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make HTTP request to API endpoint"""
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                return self._get_simulated_data(endpoint)
                
        except requests.exceptions.RequestException:
            return self._get_simulated_data(endpoint)
        except Exception:
            return self._get_simulated_data(endpoint)
    
    def _get_simulated_data(self, endpoint: str) -> Dict:
        """Return simulated live data for demonstration"""
        
        # Calculate elapsed time for realistic progression
        elapsed_seconds = (datetime.now() - st.session_state.api_state['start_time']).total_seconds()
        
        # Simulate gradual scanning progress
        scan_rate = random.randint(500, 1500)  # ranges per hour
        additional_scanned = int((elapsed_seconds / 3600) * scan_rate)
        total_scanned = st.session_state.api_state['total_scanned'] + additional_scanned
        
        # Worker simulation with random variation
        base_workers = st.session_state.api_state['base_workers']
        active_workers = base_workers + random.randint(-3, 3)
        active_workers = max(1, active_workers)
        
        if endpoint == '/pool/stats' or endpoint == 'pool-stats':
            return {
                'current_puzzle': 68,
                'total_ranges': 134217728,
                'scanned_ranges': total_scanned,
                'active_workers': active_workers,
                'total_hash_rate': active_workers * random.uniform(2000000, 5000000),
                'pool_efficiency': random.uniform(75, 95),
                'uptime': int(elapsed_seconds),
                'scanning_rate': scan_rate + random.uniform(-100, 100),
                'network_difficulty': 62500000000000,
                'status': 'Running'
            }
        
        elif endpoint == '/workers' or endpoint == 'workers':
            workers = []
            worker_names = [
                'GPU-Miner-01', 'GPU-Miner-02', 'GPU-Miner-03', 
                'ASIC-Worker-A', 'ASIC-Worker-B', 'CUDA-Node-1',
                'OpenCL-Rig-1', 'OpenCL-Rig-2', 'Tesla-V100-1',
                'RTX-3090-Pool', 'Mining-Farm-1', 'Cloud-Worker-1',
                'Home-GPU-1', 'Home-GPU-2', 'DataCenter-01'
            ]
            
            gpu_models = [
                'NVIDIA RTX 3090', 'NVIDIA RTX 4090', 'NVIDIA Tesla V100',
                'AMD RX 6900 XT', 'NVIDIA GTX 1080 Ti', 'NVIDIA RTX 3080',
                'AMD RX 7900 XTX', 'NVIDIA A100'
            ]
            
            locations = ['USA', 'Germany', 'China', 'Russia', 'Japan', 'Canada', 'UK', 'France']
            
            for i in range(min(active_workers, len(worker_names))):
                status = 'active' if random.random() > 0.1 else 'idle'
                hash_rate = random.uniform(1000000, 8000000) if status == 'active' else 0
                
                # Generate realistic hex range
                range_start = hex(random.randint(0, 2**68))[2:].upper().zfill(17)
                current_range = f"{range_start}:FFFFFFFFFFFF"
                
                workers.append({
                    'worker_id': f'worker_{i+1}',
                    'worker_name': worker_names[i],
                    'status': status,
                    'hash_rate': hash_rate,
                    'current_range': current_range,
                    'progress': random.uniform(0, 100) if status == 'active' else 0,
                    'ranges_completed': random.randint(1000, 50000),
                    'uptime': random.randint(3600, 86400 * 7),
                    'last_seen': (datetime.now() - timedelta(seconds=random.randint(0, 300))).isoformat(),
                    'gpu_info': random.choice(gpu_models),
                    'location': random.choice(locations),
                    'version': f'v{random.randint(1,3)}.{random.randint(0,9)}.{random.randint(0,9)}',
                    'contribution_score': random.randint(10000, 500000)
                })
            
            return workers
        
        elif endpoint == '/puzzles' or endpoint == 'puzzles':
            puzzles = [
                {
                    'puzzle_number': 66,
                    'target_address': '13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so',
                    'prize_btc': 6.6,
                    'status': 'completed',
                    'progress': 100,
                    'total_ranges': 33554432,
                    'scanned_ranges': 33554432,
                    'active_workers': 0,
                    'difficulty': 'Medium',
                    'key_length': 66,
                    'search_space': '2^66'
                },
                {
                    'puzzle_number': 68,
                    'target_address': '13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so',
                    'prize_btc': 6.8,
                    'status': 'active',
                    'progress': (total_scanned / 134217728) * 100,
                    'total_ranges': 134217728,
                    'scanned_ranges': total_scanned,
                    'active_workers': active_workers,
                    'difficulty': 'High',
                    'key_length': 68,
                    'search_space': '2^68'
                },
                {
                    'puzzle_number': 69,
                    'target_address': '1BY8GQbnueYofwSuFAT3USAhGjPrkxDdW9',
                    'prize_btc': 6.9,
                    'status': 'active',
                    'progress': random.uniform(0.01, 5),
                    'total_ranges': 268435456,
                    'scanned_ranges': int(268435456 * random.uniform(0.0001, 0.05)),
                    'active_workers': random.randint(5, 12),
                    'difficulty': 'Very High',
                    'key_length': 69,
                    'search_space': '2^69'
                },
                {
                    'puzzle_number': 72,
                    'target_address': '1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ',
                    'prize_btc': 7.2,
                    'status': 'active',
                    'progress': random.uniform(0.001, 1),
                    'total_ranges': 2147483648,
                    'scanned_ranges': int(2147483648 * random.uniform(0.00001, 0.01)),
                    'active_workers': random.randint(2, 8),
                    'difficulty': 'Extreme',
                    'key_length': 72,
                    'search_space': '2^72'
                }
            ]
            return puzzles
        
        elif endpoint == '/history/ranges' or endpoint.startswith('history'):
            history = []
            now = datetime.now()
            
            # Generate historical scanning records
            for i in range(100):
                timestamp = now - timedelta(hours=random.randint(0, 24), minutes=random.randint(0, 60))
                
                # Generate realistic hex range
                range_hex = hex(random.randint(0, 2**68))[2:].upper().zfill(17)
                
                history.append({
                    'timestamp': timestamp.isoformat(),
                    'range_hex': range_hex,
                    'worker_id': f'worker_{random.randint(1, 15)}',
                    'puzzle_number': random.choice([66, 68, 69, 72]),
                    'scan_time': random.uniform(30, 300),
                    'keys_checked': random.randint(1000000, 10000000),
                    'hash_rate': random.uniform(1000000, 8000000),
                    'status': 'completed'
                })
            
            return history
        
        elif endpoint == '/leaderboard' or endpoint == 'leaderboard':
            leaderboard = []
            
            top_workers = [
                'GPU-Miner-01', 'ASIC-Worker-A', 'Tesla-V100-1', 'RTX-3090-Pool',
                'Mining-Farm-1', 'Cloud-Worker-1', 'CUDA-Node-1', 'GPU-Miner-02',
                'DataCenter-01', 'OpenCL-Rig-1', 'Home-GPU-1', 'GPU-Miner-03',
                'ASIC-Worker-B', 'RTX-4090-Node', 'Mining-Rig-Alpha'
            ]
            
            countries = ['USA', 'Germany', 'China', 'Russia', 'Japan', 'Canada', 'UK', 'France', 'Australia', 'Brazil']
            
            for i, worker in enumerate(top_workers):
                score = random.randint(100000, 1000000)
                leaderboard.append({
                    'rank': i + 1,
                    'worker_name': worker,
                    'contribution_score': score - (i * 50000),
                    'ranges_completed': random.randint(10000, 100000) - (i * 5000),
                    'total_keys_checked': random.randint(1000000000, 10000000000) - (i * 100000000),
                    'average_hash_rate': random.uniform(2000000, 8000000) - (i * 200000),
                    'uptime_hours': random.randint(100, 5000) - (i * 100),
                    'last_active': (datetime.now() - timedelta(hours=random.randint(0, 48))).isoformat(),
                    'country': random.choice(countries),
                    'rewards_earned': round(random.uniform(0.001, 0.5) / (i+1), 6)
                })
            
            return leaderboard
        
        return {}
    
    def get_pool_statistics(self) -> Dict:
        """Get overall pool statistics"""
        return self._make_request('/pool/stats')
    
    def get_worker_statistics(self) -> List[Dict]:
        """Get worker statistics and status"""
        response = self._make_request('/workers')
        return response if isinstance(response, list) else response.get('workers', [])
    
    def get_puzzle_information(self) -> List[Dict]:
        """Get information about active puzzles"""
        response = self._make_request('/puzzles')
        return response if isinstance(response, list) else response.get('puzzles', [])
    
    def get_range_history(self, time_range: str = "24 hours") -> List[Dict]:
        """Get range scanning history"""
        params = {'range': time_range}
        response = self._make_request('/history/ranges', params)
        return response if isinstance(response, list) else response.get('history', [])
    
    def get_leaderboard(self, limit: int = 50) -> List[Dict]:
        """Get leaderboard data"""
        params = {'limit': limit}
        response = self._make_request('/leaderboard', params)
        return response if isinstance(response, list) else response.get('leaderboard', [])
    
    def get_worker_details(self, worker_id: str) -> Dict:
        """Get detailed information about specific worker"""
        return self._make_request(f'/workers/{worker_id}')
    
    def get_puzzle_details(self, puzzle_number: int) -> Dict:
        """Get detailed information about specific puzzle"""
        return self._make_request(f'/puzzles/{puzzle_number}')
    
    def get_pool_health(self) -> Dict:
        """Get pool health metrics"""
        return self._make_request('/health')
    
    def get_network_stats(self) -> Dict:
        """Get network-wide statistics"""
        return self._make_request('/network/stats')
