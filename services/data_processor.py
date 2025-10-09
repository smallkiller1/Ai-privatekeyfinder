import pandas as pd
from typing import Dict, List, Any
from datetime import datetime, timedelta
import numpy as np

class DataProcessor:
    """Process and transform API data for dashboard display"""
    
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 300  # 5 minutes
    
    def process_pool_stats(self, raw_stats: Dict) -> Dict:
        """Process pool statistics data"""
        if not raw_stats:
            return self._get_empty_pool_stats()
        
        processed = {
            'current_puzzle': raw_stats.get('current_puzzle', 'Unknown'),
            'total_ranges': raw_stats.get('total_ranges', 0),
            'scanned_ranges': raw_stats.get('scanned_ranges', 0),
            'active_workers': raw_stats.get('active_workers', 0),
            'total_hash_rate': raw_stats.get('total_hash_rate', 0),
            'pool_efficiency': raw_stats.get('pool_efficiency', 0),
            'uptime': raw_stats.get('uptime', 0),
            'last_block_found': raw_stats.get('last_block_found', None),
            'network_difficulty': raw_stats.get('network_difficulty', 0),
            'estimated_completion': raw_stats.get('estimated_completion', None)
        }
        
        # Calculate additional metrics
        if processed['total_ranges'] > 0:
            processed['completion_percentage'] = (
                processed['scanned_ranges'] / processed['total_ranges']
            ) * 100
        else:
            processed['completion_percentage'] = 0
        
        # Calculate scanning rate (ranges per hour)
        processed['scanning_rate'] = raw_stats.get('scanning_rate', 0)
        
        return processed
    
    def process_worker_data(self, raw_workers: List[Dict], min_workers: int = 0) -> List[Dict]:
        """Process worker data"""
        if not raw_workers:
            return []
        
        processed_workers = []
        
        for worker in raw_workers:
            if not isinstance(worker, dict):
                continue
                
            processed_worker = {
                'worker_id': worker.get('worker_id', 'Unknown'),
                'worker_name': worker.get('worker_name', worker.get('name', 'Unknown')),
                'status': worker.get('status', 'inactive'),
                'hash_rate': worker.get('hash_rate', 0),
                'current_range': worker.get('current_range', 'None'),
                'progress': worker.get('progress', 0),
                'ranges_completed': worker.get('ranges_completed', 0),
                'uptime': worker.get('uptime', 0),
                'last_seen': worker.get('last_seen', datetime.now().isoformat()),
                'gpu_info': worker.get('gpu_info', 'Unknown'),
                'location': worker.get('location', 'Unknown'),
                'version': worker.get('version', 'Unknown'),
                'contribution_score': worker.get('contribution_score', 0)
            }
            
            # Filter by minimum worker requirement
            if processed_worker['ranges_completed'] >= min_workers:
                processed_workers.append(processed_worker)
        
        # Sort by contribution score
        processed_workers.sort(key=lambda x: x['contribution_score'], reverse=True)
        
        return processed_workers
    
    def process_puzzle_data(self, raw_puzzles: List[Dict], selected_puzzles: List[int]) -> List[Dict]:
        """Process puzzle information"""
        if not raw_puzzles:
            return self._get_default_puzzles()
        
        processed_puzzles = []
        
        for puzzle in raw_puzzles:
            if not isinstance(puzzle, dict):
                continue
                
            puzzle_number = puzzle.get('puzzle_number', 0)
            
            # Filter by selected puzzles
            if selected_puzzles and puzzle_number not in selected_puzzles:
                continue
            
            processed_puzzle = {
                'puzzle_number': puzzle_number,
                'target_address': puzzle.get('target_address', 'Unknown'),
                'prize_btc': puzzle.get('prize_btc', 0),
                'status': puzzle.get('status', 'inactive'),
                'progress': puzzle.get('progress', 0),
                'total_ranges': puzzle.get('total_ranges', 0),
                'scanned_ranges': puzzle.get('scanned_ranges', 0),
                'active_workers': puzzle.get('active_workers', 0),
                'estimated_time': puzzle.get('estimated_time', None),
                'difficulty': puzzle.get('difficulty', 'Unknown'),
                'key_length': puzzle.get('key_length', 0),
                'search_space': puzzle.get('search_space', 0)
            }
            
            # Calculate completion percentage
            if processed_puzzle['total_ranges'] > 0:
                processed_puzzle['completion_percentage'] = (
                    processed_puzzle['scanned_ranges'] / processed_puzzle['total_ranges']
                ) * 100
            else:
                processed_puzzle['completion_percentage'] = 0
            
            processed_puzzles.append(processed_puzzle)
        
        return processed_puzzles
    
    def process_range_history(self, raw_history: List[Dict]) -> pd.DataFrame:
        """Process range scanning history into DataFrame"""
        if not raw_history:
            return pd.DataFrame()
        
        df_data = []
        
        for entry in raw_history:
            if not isinstance(entry, dict):
                continue
                
            processed_entry = {
                'timestamp': pd.to_datetime(entry.get('timestamp', datetime.now())),
                'range_hex': entry.get('range_hex', 'Unknown'),
                'worker_id': entry.get('worker_id', 'Unknown'),
                'puzzle_number': entry.get('puzzle_number', 0),
                'scan_time': entry.get('scan_time', 0),
                'keys_checked': entry.get('keys_checked', 0),
                'hash_rate': entry.get('hash_rate', 0),
                'status': entry.get('status', 'completed')
            }
            
            df_data.append(processed_entry)
        
        df = pd.DataFrame(df_data)
        
        if not df.empty:
            df = df.sort_values('timestamp', ascending=False)
        
        return df
    
    def process_leaderboard_data(self, raw_leaderboard: List[Dict]) -> List[Dict]:
        """Process leaderboard data"""
        if not raw_leaderboard:
            return []
        
        processed_leaderboard = []
        
        for i, entry in enumerate(raw_leaderboard):
            if not isinstance(entry, dict):
                continue
                
            processed_entry = {
                'rank': i + 1,
                'worker_name': entry.get('worker_name', entry.get('name', f'Worker_{i+1}')),
                'contribution_score': entry.get('contribution_score', 0),
                'ranges_completed': entry.get('ranges_completed', 0),
                'total_keys_checked': entry.get('total_keys_checked', 0),
                'average_hash_rate': entry.get('average_hash_rate', 0),
                'uptime_hours': entry.get('uptime_hours', 0),
                'last_active': entry.get('last_active', 'Unknown'),
                'country': entry.get('country', 'Unknown'),
                'rewards_earned': entry.get('rewards_earned', 0)
            }
            
            processed_leaderboard.append(processed_entry)
        
        return processed_leaderboard
    
    def calculate_performance_metrics(self, history_df: pd.DataFrame) -> Dict:
        """Calculate performance metrics from history data"""
        if history_df.empty:
            return {}
        
        metrics = {
            'total_ranges_scanned': len(history_df),
            'average_scan_time': history_df['scan_time'].mean() if 'scan_time' in history_df.columns else 0,
            'total_keys_checked': history_df['keys_checked'].sum() if 'keys_checked' in history_df.columns else 0,
            'average_hash_rate': history_df['hash_rate'].mean() if 'hash_rate' in history_df.columns else 0,
            'peak_hash_rate': history_df['hash_rate'].max() if 'hash_rate' in history_df.columns else 0,
            'unique_workers': history_df['worker_id'].nunique() if 'worker_id' in history_df.columns else 0
        }
        
        # Calculate hourly statistics
        if 'timestamp' in history_df.columns:
            history_df['hour'] = history_df['timestamp'].dt.floor('h')
            hourly_stats = history_df.groupby('hour').agg({
                'range_hex': 'count',
                'hash_rate': 'mean',
                'keys_checked': 'sum'
            }).reset_index()
            
            metrics['hourly_stats'] = hourly_stats
        
        return metrics
    
    def _get_empty_pool_stats(self) -> Dict:
        """Return empty pool statistics"""
        return {
            'current_puzzle': 'No Data',
            'total_ranges': 0,
            'scanned_ranges': 0,
            'active_workers': 0,
            'total_hash_rate': 0,
            'pool_efficiency': 0,
            'completion_percentage': 0,
            'scanning_rate': 0,
            'uptime': 0,
            'last_block_found': None,
            'network_difficulty': 0,
            'estimated_completion': None
        }
    
    def _get_default_puzzles(self) -> List[Dict]:
        """Return default puzzle information"""
        return [
            {
                'puzzle_number': 68,
                'target_address': '13zb1hQbWVsc2S7ZTZnP2G4undNNpdh5so',
                'prize_btc': 6.8,
                'status': 'No Data',
                'progress': 0,
                'total_ranges': 134217728,
                'scanned_ranges': 0,
                'active_workers': 0,
                'completion_percentage': 0,
                'difficulty': 'High',
                'key_length': 68,
                'search_space': '2^68'
            }
        ]
