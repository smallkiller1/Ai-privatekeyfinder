import requests
import os
from typing import Dict, List, Optional
import streamlit as st
from datetime import datetime, timedelta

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
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make HTTP request to API endpoint"""
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                st.warning(f"API request failed with status {response.status_code}")
                return self._get_fallback_data(endpoint)
                
        except requests.exceptions.RequestException as e:
            st.error(f"Network error: {str(e)}")
            return self._get_fallback_data(endpoint)
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")
            return self._get_fallback_data(endpoint)
    
    def _get_fallback_data(self, endpoint: str) -> Dict:
        """Return fallback data when API is unavailable"""
        fallback_data = {
            'pool-stats': {
                'current_puzzle': 68,
                'total_ranges': 0,
                'scanned_ranges': 0,
                'active_workers': 0,
                'total_hash_rate': 0,
                'pool_efficiency': 0,
                'status': 'API Unavailable'
            },
            'workers': [],
            'puzzles': [
                {
                    'puzzle_number': 68,
                    'target_address': '13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so',
                    'prize_btc': 6.8,
                    'status': 'active',
                    'progress': 0,
                    'total_ranges': 134217728,
                    'scanned_ranges': 0
                },
                {
                    'puzzle_number': 69,
                    'target_address': '1BY8GQbnueYofwSuFAT3USAhGjPrkxDdW9',
                    'prize_btc': 6.9,
                    'status': 'active',
                    'progress': 0,
                    'total_ranges': 268435456,
                    'scanned_ranges': 0
                },
                {
                    'puzzle_number': 72,
                    'target_address': '1MVDYgVaSN6iKKEsbzRUAYFrYJadLYZvvZ',
                    'prize_btc': 7.2,
                    'status': 'active',
                    'progress': 0,
                    'total_ranges': 2147483648,
                    'scanned_ranges': 0
                }
            ],
            'history': [],
            'leaderboard': []
        }
        
        return fallback_data.get(endpoint.replace('/', '-'), {})
    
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
