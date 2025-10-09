import streamlit as st
from typing import Dict, List
from utils.helpers import format_number, format_hash_rate, get_time_ago

class Dashboard:
    """Main dashboard component for displaying pool information"""
    
    def __init__(self):
        self.theme_colors = {
            'primary': '#F59E0B',
            'success': '#10B981',
            'warning': '#F59E0B',
            'danger': '#EF4444',
            'info': '#3B82F6'
        }
    
    def display_overview_metrics(self, stats: Dict):
        """Display key metrics overview"""
        
        # Create 4 columns for main metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="🎯 Current Puzzle",
                value=str(stats.get('current_puzzle', 'N/A')),
                help="Currently active Bitcoin puzzle being solved"
            )
        
        with col2:
            ranges_scanned = stats.get('scanned_ranges', 0)
            total_ranges = stats.get('total_ranges', 1)
            completion = (ranges_scanned / total_ranges * 100) if total_ranges > 0 else 0
            
            st.metric(
                label="📊 Progress",
                value=f"{completion:.2f}%",
                delta=f"{format_number(ranges_scanned)}/{format_number(total_ranges)}",
                help="Overall scanning progress across all puzzles"
            )
        
        with col3:
            active_workers = stats.get('active_workers', 0)
            st.metric(
                label="👥 Active Workers",
                value=str(active_workers),
                delta="Online" if active_workers > 0 else "No workers",
                delta_color="normal" if active_workers > 0 else "off",
                help="Number of currently active workers"
            )
        
        with col4:
            hash_rate = stats.get('total_hash_rate', 0)
            st.metric(
                label="⚡ Hash Rate",
                value=format_hash_rate(hash_rate),
                help="Total combined hash rate of all workers"
            )
        
        # Additional metrics row
        col5, col6, col7, col8 = st.columns(4)
        
        with col5:
            efficiency = stats.get('pool_efficiency', 0)
            st.metric(
                label="🎯 Pool Efficiency",
                value=f"{efficiency:.1f}%",
                help="Pool operational efficiency"
            )
        
        with col6:
            scanning_rate = stats.get('scanning_rate', 0)
            st.metric(
                label="🚀 Scan Rate",
                value=f"{scanning_rate:.1f}/hr",
                help="Ranges scanned per hour"
            )
        
        with col7:
            uptime = stats.get('uptime', 0)
            uptime_hours = uptime / 3600 if uptime > 0 else 0
            st.metric(
                label="⏰ Uptime",
                value=f"{uptime_hours:.1f}h",
                help="Pool uptime in hours"
            )
        
        with col8:
            difficulty = stats.get('network_difficulty', 0)
            st.metric(
                label="💎 Difficulty",
                value=format_number(difficulty),
                help="Current network difficulty"
            )
        
        # Progress bar for overall completion
        if stats.get('total_ranges', 0) > 0:
            progress_value = stats.get('scanned_ranges', 0) / stats.get('total_ranges', 1)
            st.progress(progress_value, text=f"Overall Progress: {progress_value*100:.4f}%")
    
    def display_puzzle_card(self, puzzle: Dict):
        """Display individual puzzle information card"""
        
        puzzle_number = puzzle.get('puzzle_number', 0)
        target_address = puzzle.get('target_address', 'Unknown')
        prize_btc = puzzle.get('prize_btc', 0)
        status = puzzle.get('status', 'inactive')
        progress = puzzle.get('completion_percentage', 0)
        active_workers = puzzle.get('active_workers', 0)
        
        # Determine status color
        status_color = {
            'active': '#10B981',
            'inactive': '#EF4444',
            'paused': '#F59E0B',
            'completed': '#6366F1'
        }.get(status.lower(), '#6B7280')
        
        # Create puzzle card
        st.markdown(f"""
        <div class="puzzle-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h3 style="color: #F59E0B; margin: 0;">Puzzle {puzzle_number}</h3>
                <span style="color: {status_color}; font-weight: bold; text-transform: uppercase;">{status}</span>
            </div>
            
            <div style="margin-bottom: 1rem;">
                <strong>Target Address:</strong><br>
                <code style="font-size: 0.8em; background-color: #374151; padding: 0.2rem 0.4rem; border-radius: 4px;">
                    {target_address}
                </code>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                <div>
                    <strong>Prize:</strong><br>
                    <span style="color: #F59E0B; font-size: 1.2em;">{prize_btc} BTC</span>
                </div>
                <div>
                    <strong>Active Workers:</strong><br>
                    <span style="color: #3B82F6;">{active_workers}</span>
                </div>
            </div>
            
            <div style="margin-bottom: 0.5rem;">
                <strong>Progress: {progress:.6f}%</strong>
            </div>
            <div style="background-color: #374151; border-radius: 8px; height: 8px; overflow: hidden;">
                <div style="background-color: #F59E0B; height: 100%; width: {min(progress, 100)}%; transition: width 0.3s ease;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Additional puzzle metrics
        with st.expander(f"📊 Puzzle {puzzle_number} Details"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Key Length:** {puzzle.get('key_length', 'Unknown')} bits")
                st.write(f"**Search Space:** {puzzle.get('search_space', 'Unknown')}")
                st.write(f"**Difficulty:** {puzzle.get('difficulty', 'Unknown')}")
            
            with col2:
                total_ranges = puzzle.get('total_ranges', 0)
                scanned_ranges = puzzle.get('scanned_ranges', 0)
                st.write(f"**Total Ranges:** {format_number(total_ranges)}")
                st.write(f"**Scanned Ranges:** {format_number(scanned_ranges)}")
                
                estimated_time = puzzle.get('estimated_time')
                if estimated_time:
                    st.write(f"**Est. Completion:** {estimated_time}")
                else:
                    st.write("**Est. Completion:** Unknown")
    
    def display_worker_status_summary(self, workers: List[Dict]):
        """Display worker status summary"""
        
        if not workers:
            st.warning("No worker data available")
            return
        
        # Calculate summary statistics
        total_workers = len(workers)
        active_workers = len([w for w in workers if w.get('status') == 'active'])
        total_hash_rate = sum(w.get('hash_rate', 0) for w in workers)
        total_ranges_completed = sum(w.get('ranges_completed', 0) for w in workers)
        
        # Display summary cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Workers", total_workers)
        
        with col2:
            st.metric("Active Workers", active_workers)
        
        with col3:
            st.metric("Combined Hash Rate", format_hash_rate(total_hash_rate))
        
        with col4:
            st.metric("Total Ranges Completed", format_number(total_ranges_completed))
        
        # Worker status breakdown
        status_counts = {}
        for worker in workers:
            status = worker.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        st.subheader("Worker Status Distribution")
        
        cols = st.columns(len(status_counts) if status_counts else 1)
        for i, (status, count) in enumerate(status_counts.items()):
            with cols[i % len(cols)]:
                color = {
                    'active': '#10B981',
                    'inactive': '#EF4444',
                    'idle': '#F59E0B'
                }.get(status, '#6B7280')
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; background-color: #1F2937; border-radius: 8px; border-left: 4px solid {color};">
                    <h3 style="color: {color}; margin: 0;">{count}</h3>
                    <p style="margin: 0; text-transform: capitalize;">{status}</p>
                </div>
                """, unsafe_allow_html=True)
    
    def display_system_alerts(self, stats: Dict):
        """Display system alerts and notifications"""
        
        alerts = []
        
        # Check for various alert conditions
        if stats.get('active_workers', 0) == 0:
            alerts.append(('warning', 'No active workers detected'))
        
        if stats.get('pool_efficiency', 0) < 50:
            alerts.append(('warning', 'Pool efficiency is below 50%'))
        
        if stats.get('total_hash_rate', 0) == 0:
            alerts.append(('error', 'No hash rate detected'))
        
        # Display alerts
        if alerts:
            st.subheader("🚨 System Alerts")
            
            for alert_type, message in alerts:
                if alert_type == 'warning':
                    st.warning(message)
                elif alert_type == 'error':
                    st.error(message)
                elif alert_type == 'info':
                    st.info(message)
                elif alert_type == 'success':
                    st.success(message)
