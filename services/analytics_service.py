import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class AnalyticsService:
    """Service for detailed worker analytics and predictions"""
    
    def __init__(self):
        self._init_analytics_state()
    
    def _init_analytics_state(self):
        """Initialize analytics state"""
        if 'worker_history' not in st.session_state:
            st.session_state.worker_history = {}
        
        if 'performance_data' not in st.session_state:
            st.session_state.performance_data = []
    
    def track_worker_performance(self, workers: List[Dict]):
        """Track worker performance over time"""
        
        timestamp = datetime.now()
        
        for worker in workers:
            worker_id = worker.get('worker_id')
            
            if worker_id not in st.session_state.worker_history:
                st.session_state.worker_history[worker_id] = []
            
            # Add performance snapshot
            snapshot = {
                'timestamp': timestamp,
                'hash_rate': worker.get('hash_rate', 0),
                'status': worker.get('status', 'unknown'),
                'progress': worker.get('progress', 0),
                'ranges_completed': worker.get('ranges_completed', 0)
            }
            
            st.session_state.worker_history[worker_id].append(snapshot)
            
            # Keep only last 100 snapshots
            if len(st.session_state.worker_history[worker_id]) > 100:
                st.session_state.worker_history[worker_id] = st.session_state.worker_history[worker_id][-100:]
    
    def show_worker_analytics(self, worker_id: str):
        """Display detailed analytics for a specific worker"""
        
        if worker_id not in st.session_state.worker_history:
            st.info("No historical data available for this worker")
            return
        
        history = st.session_state.worker_history[worker_id]
        
        if len(history) < 2:
            st.info("Collecting performance data...")
            return
        
        # Create DataFrame
        df = pd.DataFrame(history)
        
        # Performance chart
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Hash Rate Over Time', 'Progress Over Time'),
            vertical_spacing=0.15
        )
        
        # Hash rate line
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['hash_rate'],
                mode='lines+markers',
                name='Hash Rate',
                line=dict(color='#F59E0B', width=2)
            ),
            row=1, col=1
        )
        
        # Progress line
        fig.add_trace(
            go.Scatter(
                x=df['timestamp'],
                y=df['progress'],
                mode='lines+markers',
                name='Progress',
                line=dict(color='#10B981', width=2)
            ),
            row=2, col=1
        )
        
        fig.update_layout(
            height=500,
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white'
        )
        
        fig.update_xaxes(gridcolor='#374151')
        fig.update_yaxes(gridcolor='#374151')
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            avg_hash_rate = df['hash_rate'].mean()
            st.metric("Avg Hash Rate", f"{avg_hash_rate/1000000:.2f} MH/s")
        
        with col2:
            max_hash_rate = df['hash_rate'].max()
            st.metric("Peak Hash Rate", f"{max_hash_rate/1000000:.2f} MH/s")
        
        with col3:
            uptime_pct = (df['status'] == 'active').sum() / len(df) * 100
            st.metric("Uptime", f"{uptime_pct:.1f}%")
        
        with col4:
            ranges_completed = df['ranges_completed'].iloc[-1] if len(df) > 0 else 0
            st.metric("Ranges Done", ranges_completed)
    
    def predict_completion_time(self, puzzle_data: Dict) -> Optional[str]:
        """Predict completion time for a puzzle"""
        
        total_ranges = puzzle_data.get('total_ranges', 0)
        scanned_ranges = puzzle_data.get('scanned_ranges', 0)
        active_workers = puzzle_data.get('active_workers', 0)
        
        if total_ranges == 0 or active_workers == 0:
            return None
        
        # Calculate scanning rate from session state
        if 'api_state' in st.session_state:
            elapsed_seconds = (datetime.now() - st.session_state.api_state['start_time']).total_seconds()
            
            if elapsed_seconds > 0:
                scan_rate_per_second = scanned_ranges / elapsed_seconds
                remaining_ranges = total_ranges - scanned_ranges
                
                if scan_rate_per_second > 0:
                    estimated_seconds = remaining_ranges / scan_rate_per_second
                    
                    # Convert to human readable
                    if estimated_seconds < 3600:
                        return f"{estimated_seconds/60:.0f} minutes"
                    elif estimated_seconds < 86400:
                        return f"{estimated_seconds/3600:.1f} hours"
                    elif estimated_seconds < 86400 * 30:
                        return f"{estimated_seconds/86400:.1f} days"
                    elif estimated_seconds < 86400 * 365:
                        return f"{estimated_seconds/(86400*30):.1f} months"
                    else:
                        return f"{estimated_seconds/(86400*365):.1f} years"
        
        return "Calculating..."
    
    def show_completion_predictions(self, puzzles: List[Dict]):
        """Show completion predictions for all active puzzles"""
        
        st.subheader("🔮 Completion Time Predictions")
        
        for puzzle in puzzles:
            if puzzle.get('status') == 'active':
                puzzle_number = puzzle.get('puzzle_number')
                progress = puzzle.get('progress', 0)
                prediction = self.predict_completion_time(puzzle)
                
                col1, col2, col3 = st.columns([1, 2, 1])
                
                with col1:
                    st.markdown(f"**Puzzle {puzzle_number}**")
                
                with col2:
                    st.progress(min(progress / 100, 1.0), text=f"{progress:.4f}%")
                
                with col3:
                    if prediction:
                        st.markdown(f"*~{prediction}*")
                    else:
                        st.markdown("*Calculating...*")
        
        st.markdown("---")
        st.caption("⚠️ Predictions are estimates based on current scanning rate and may vary significantly")
    
    def calculate_pool_trends(self, history: List[Dict]) -> Dict:
        """Calculate pool performance trends"""
        
        if not history:
            return {}
        
        df = pd.DataFrame(history)
        
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
            
            # Calculate trends
            recent_hour = df[df['timestamp'] > datetime.now() - timedelta(hours=1)]
            last_24h = df[df['timestamp'] > datetime.now() - timedelta(hours=24)]
            
            trends = {
                'recent_hour_scans': len(recent_hour),
                'last_24h_scans': len(last_24h),
                'avg_scan_time': df['scan_time'].mean() if 'scan_time' in df.columns else 0,
                'total_keys_checked': df['keys_checked'].sum() if 'keys_checked' in df.columns else 0
            }
            
            return trends
        
        return {}
    
    def show_pool_trends(self, history: List[Dict]):
        """Display pool performance trends"""
        
        trends = self.calculate_pool_trends(history)
        
        if not trends:
            st.info("No trend data available")
            return
        
        st.subheader("📊 Pool Performance Trends")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Scans (Last Hour)", trends.get('recent_hour_scans', 0))
        
        with col2:
            st.metric("Scans (24 Hours)", trends.get('last_24h_scans', 0))
        
        with col3:
            avg_time = trends.get('avg_scan_time', 0)
            st.metric("Avg Scan Time", f"{avg_time:.1f}s")
        
        with col4:
            from utils.helpers import format_number
            keys = trends.get('total_keys_checked', 0)
            st.metric("Total Keys Checked", format_number(keys))
