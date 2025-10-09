import streamlit as st
import pandas as pd
from typing import Dict, List
from datetime import datetime
import numpy as np
from utils.helpers import format_number, format_hash_rate, get_time_ago

class TableRenderer:
    """Component for rendering interactive tables"""
    
    def __init__(self):
        pass
    
    def render_worker_table(self, workers: List[Dict]):
        """Render worker status table"""
        
        if not workers:
            st.info("No worker data available")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(workers)
        
        if df.empty:
            st.info("No worker data to display")
            return
        
        # Select and rename columns for display
        display_columns = {
            'worker_name': 'Worker Name',
            'status': 'Status',
            'hash_rate': 'Hash Rate',
            'current_range': 'Current Range',
            'progress': 'Progress (%)',
            'ranges_completed': 'Ranges Done',
            'gpu_info': 'GPU Info',
            'last_seen': 'Last Seen'
        }
        
        # Filter DataFrame to only include available columns
        available_columns = {k: v for k, v in display_columns.items() if k in df.columns}
        
        if not available_columns:
            st.warning("No worker data columns available")
            return
        
        display_df = df[list(available_columns.keys())].copy()
        display_df = display_df.rename(columns=available_columns)
        
        # Format columns
        if 'Hash Rate' in display_df.columns:
            display_df['Hash Rate'] = display_df['Hash Rate'].apply(lambda x: format_hash_rate(x) if pd.notna(x) else 'N/A')
        
        if 'Ranges Done' in display_df.columns:
            display_df['Ranges Done'] = display_df['Ranges Done'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Progress (%)' in display_df.columns:
            display_df['Progress (%)'] = display_df['Progress (%)'].apply(lambda x: f"{x:.2f}%" if pd.notna(x) else '0%')
        
        if 'Last Seen' in display_df.columns:
            display_df['Last Seen'] = display_df['Last Seen'].apply(lambda x: get_time_ago(x) if pd.notna(x) else 'Unknown')
        
        if 'Current Range' in display_df.columns:
            display_df['Current Range'] = display_df['Current Range'].apply(lambda x: str(x)[:16] + '...' if len(str(x)) > 16 else str(x))
        
        # Color code status
        def color_status(val):
            colors = {
                'active': 'background-color: #10B981; color: white',
                'inactive': 'background-color: #EF4444; color: white',
                'idle': 'background-color: #F59E0B; color: white'
            }
            return colors.get(str(val).lower(), '')
        
        # Apply styling if Status column exists
        if 'Status' in display_df.columns:
            styled_df = display_df.style.applymap(color_status, subset=['Status'])
            st.dataframe(styled_df, use_container_width=True, hide_index=True)
        else:
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # Worker summary statistics
        if len(df) > 0:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                active_count = len(df[df['status'] == 'active']) if 'status' in df.columns else 0
                st.metric("Active Workers", active_count)
            
            with col2:
                avg_hash_rate = df['hash_rate'].mean() if 'hash_rate' in df.columns else 0
                st.metric("Avg Hash Rate", format_hash_rate(avg_hash_rate))
            
            with col3:
                total_ranges = df['ranges_completed'].sum() if 'ranges_completed' in df.columns else 0
                st.metric("Total Ranges", format_number(total_ranges))
            
            with col4:
                avg_progress = df['progress'].mean() if 'progress' in df.columns else 0
                st.metric("Avg Progress", f"{avg_progress:.2f}%")
    
    def render_range_history_table(self, history_data: List[Dict]):
        """Render range scanning history table"""
        
        if not history_data:
            st.info("No range history data available")
            return
        
        df = pd.DataFrame(history_data)
        
        if df.empty:
            st.info("No history data to display")
            return
        
        # Select columns for display
        display_columns = {
            'timestamp': 'Timestamp',
            'range_hex': 'Range (HEX)',
            'worker_id': 'Worker',
            'puzzle_number': 'Puzzle',
            'scan_time': 'Scan Time (s)',
            'keys_checked': 'Keys Checked',
            'hash_rate': 'Hash Rate',
            'status': 'Status'
        }
        
        # Filter available columns
        available_columns = {k: v for k, v in display_columns.items() if k in df.columns}
        
        if not available_columns:
            st.warning("No history data columns available")
            return
        
        display_df = df[list(available_columns.keys())].copy()
        display_df = display_df.rename(columns=available_columns)
        
        # Format columns
        if 'Timestamp' in display_df.columns:
            display_df['Timestamp'] = pd.to_datetime(display_df['Timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        if 'Keys Checked' in display_df.columns:
            display_df['Keys Checked'] = display_df['Keys Checked'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Hash Rate' in display_df.columns:
            display_df['Hash Rate'] = display_df['Hash Rate'].apply(lambda x: format_hash_rate(x) if pd.notna(x) else 'N/A')
        
        if 'Range (HEX)' in display_df.columns:
            display_df['Range (HEX)'] = display_df['Range (HEX)'].apply(lambda x: str(x).upper())
        
        # Sort by timestamp (most recent first)
        if 'Timestamp' in display_df.columns:
            display_df = display_df.sort_values('Timestamp', ascending=False)
        
        # Display table
        st.dataframe(display_df.head(100), use_container_width=True, hide_index=True)
        
        # Show total count
        st.info(f"Showing latest 100 entries out of {len(df)} total records")
    
    def render_leaderboard_table(self, leaderboard_data: List[Dict]):
        """Render leaderboard table"""
        
        if not leaderboard_data:
            st.info("No leaderboard data available")
            return
        
        df = pd.DataFrame(leaderboard_data)
        
        if df.empty:
            st.info("No leaderboard data to display")
            return
        
        # Ensure rank column exists
        if 'rank' not in df.columns:
            df['rank'] = range(1, len(df) + 1)
        
        # Select columns for display
        display_columns = {
            'rank': 'Rank',
            'worker_name': 'Worker Name',
            'contribution_score': 'Contribution Score',
            'ranges_completed': 'Ranges Completed',
            'total_keys_checked': 'Total Keys Checked',
            'average_hash_rate': 'Avg Hash Rate',
            'uptime_hours': 'Uptime (Hours)',
            'country': 'Country'
        }
        
        # Filter available columns
        available_columns = {k: v for k, v in display_columns.items() if k in df.columns}
        
        if not available_columns:
            st.warning("No leaderboard data columns available")
            return
        
        display_df = df[list(available_columns.keys())].copy()
        display_df = display_df.rename(columns=available_columns)
        
        # Format columns
        if 'Contribution Score' in display_df.columns:
            display_df['Contribution Score'] = display_df['Contribution Score'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Ranges Completed' in display_df.columns:
            display_df['Ranges Completed'] = display_df['Ranges Completed'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Total Keys Checked' in display_df.columns:
            display_df['Total Keys Checked'] = display_df['Total Keys Checked'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Avg Hash Rate' in display_df.columns:
            display_df['Avg Hash Rate'] = display_df['Avg Hash Rate'].apply(lambda x: format_hash_rate(x) if pd.notna(x) else 'N/A')
        
        if 'Uptime (Hours)' in display_df.columns:
            display_df['Uptime (Hours)'] = display_df['Uptime (Hours)'].apply(lambda x: f"{x:.1f}" if pd.notna(x) else '0.0')
        
        # Style the leaderboard table
        def highlight_top_ranks(row):
            if row.name < 3:  # Top 3
                return ['background-color: #F59E0B; color: white'] * len(row)
            elif row.name < 10:  # Top 10
                return ['background-color: #1F2937; color: white'] * len(row)
            else:
                return [''] * len(row)
        
        # Apply styling
        styled_df = display_df.head(50).style.apply(highlight_top_ranks, axis=1)
        st.dataframe(styled_df, use_container_width=True, hide_index=True)
        
        # Leaderboard statistics
        if len(df) > 0:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_participants = len(df)
                st.metric("Total Participants", total_participants)
            
            with col2:
                if 'ranges_completed' in df.columns:
                    total_ranges_completed = df['ranges_completed'].sum()
                    st.metric("Total Ranges", format_number(total_ranges_completed))
                else:
                    st.metric("Total Ranges", "N/A")
            
            with col3:
                if 'average_hash_rate' in df.columns:
                    avg_hash_rate = df['average_hash_rate'].mean()
                    st.metric("Avg Hash Rate", format_hash_rate(avg_hash_rate))
                else:
                    st.metric("Avg Hash Rate", "N/A")
            
            with col4:
                if 'uptime_hours' in df.columns:
                    total_uptime = df['uptime_hours'].sum()
                    st.metric("Total Uptime", f"{total_uptime:.0f}h")
                else:
                    st.metric("Total Uptime", "N/A")
    
    def render_puzzle_progress_table(self, puzzles: List[Dict]):
        """Render puzzle progress table"""
        
        if not puzzles:
            st.info("No puzzle data available")
            return
        
        df = pd.DataFrame(puzzles)
        
        if df.empty:
            st.info("No puzzle data to display")
            return
        
        # Select columns for display
        display_columns = {
            'puzzle_number': 'Puzzle #',
            'target_address': 'Target Address',
            'prize_btc': 'Prize (BTC)',
            'completion_percentage': 'Progress (%)',
            'active_workers': 'Active Workers',
            'scanned_ranges': 'Scanned Ranges',
            'total_ranges': 'Total Ranges',
            'status': 'Status'
        }
        
        # Filter available columns
        available_columns = {k: v for k, v in display_columns.items() if k in df.columns}
        
        if not available_columns:
            st.warning("No puzzle data columns available")
            return
        
        display_df = df[list(available_columns.keys())].copy()
        display_df = display_df.rename(columns=available_columns)
        
        # Format columns
        if 'Progress (%)' in display_df.columns:
            display_df['Progress (%)'] = display_df['Progress (%)'].apply(lambda x: f"{x:.6f}%" if pd.notna(x) else '0%')
        
        if 'Prize (BTC)' in display_df.columns:
            display_df['Prize (BTC)'] = display_df['Prize (BTC)'].apply(lambda x: f"{x:.1f}" if pd.notna(x) else '0.0')
        
        if 'Scanned Ranges' in display_df.columns:
            display_df['Scanned Ranges'] = display_df['Scanned Ranges'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Total Ranges' in display_df.columns:
            display_df['Total Ranges'] = display_df['Total Ranges'].apply(lambda x: format_number(x) if pd.notna(x) else '0')
        
        if 'Target Address' in display_df.columns:
            display_df['Target Address'] = display_df['Target Address'].apply(lambda x: str(x)[:20] + '...' if len(str(x)) > 20 else str(x))
        
        # Color code status
        def color_status(val):
            colors = {
                'active': 'background-color: #10B981; color: white',
                'inactive': 'background-color: #EF4444; color: white',
                'paused': 'background-color: #F59E0B; color: white',
                'completed': 'background-color: #6366F1; color: white'
            }
            return colors.get(str(val).lower(), '')
        
        # Apply styling if Status column exists
        if 'Status' in display_df.columns:
            styled_df = display_df.style.applymap(color_status, subset=['Status'])
            st.dataframe(styled_df, use_container_width=True, hide_index=True)
        else:
            st.dataframe(display_df, use_container_width=True, hide_index=True)
