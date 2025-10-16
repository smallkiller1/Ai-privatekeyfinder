import streamlit as st
import time
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os

# Import custom modules
from services.api_client import BTCPuzzleAPI
from services.data_processor import DataProcessor
from services.realtime_service import RealtimeService
from services.notification_service import NotificationService
from services.analytics_service import AnalyticsService
from components.dashboard import Dashboard
from components.charts import ChartRenderer
from components.tables import TableRenderer
from components.auth_ui import AuthUI
from components.vanity_search import VanitySearchUI
from components.cloud_search import CloudSearchUI
from utils.helpers import format_number, format_hash_rate, get_time_ago

# Page configuration
st.set_page_config(
    page_title="Bitbill Pool Dashboard",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme with Bitcoin orange accents
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #F59E0B, #D97706);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .metric-card {
        background-color: #1F2937;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #F59E0B;
        margin-bottom: 1rem;
    }
    .status-active {
        color: #10B981;
        font-weight: bold;
    }
    .status-inactive {
        color: #EF4444;
        font-weight: bold;
    }
    .puzzle-card {
        background: linear-gradient(135deg, #1F2937, #374151);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #F59E0B;
        margin-bottom: 1rem;
    }
    .worker-progress {
        background-color: #374151;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Initialize authentication
    auth_ui = AuthUI()
    
    # Check if user is authenticated
    if not auth_ui.is_authenticated():
        auth_ui.show_login_page()
        return
    
    # Initialize API client and data processor
    api_client = BTCPuzzleAPI()
    data_processor = DataProcessor()
    realtime_service = RealtimeService()
    notification_service = NotificationService()
    analytics_service = AnalyticsService()
    dashboard = Dashboard()
    chart_renderer = ChartRenderer()
    table_renderer = TableRenderer()
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>₿ Bitbill Pool Dashboard</h1>
        <p>Real-time monitoring of Bitcoin puzzle solving pool statistics</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for settings and filters
    with st.sidebar:
        # Show user info and logout
        auth_ui.show_user_sidebar()
        st.header("🔧 Settings")
        
        # Real-time updates toggle
        realtime_enabled = st.toggle("Live Updates", value=realtime_service.is_enabled(), 
                                     help="Enable real-time worker status updates")
        if realtime_enabled != realtime_service.is_enabled():
            realtime_service.toggle_realtime()
        
        # Auto-refresh toggle
        auto_refresh = st.toggle("Auto Refresh", value=True, help="Automatically refresh data every 30 seconds")
        
        # Refresh interval
        refresh_interval = st.selectbox(
            "Refresh Interval",
            [10, 30, 60, 120, 300],
            index=1,
            format_func=lambda x: f"{x} seconds",
            help="How often to refresh the data"
        )
        
        # Puzzle filter
        st.subheader("🎯 Puzzle Filter")
        selected_puzzles = st.multiselect(
            "Select Puzzles",
            [66, 67, 68, 69, 70, 72],
            default=[68, 69, 72],
            help="Filter data by puzzle numbers"
        )
        
        # Worker count filter
        st.subheader("👥 Worker Filters")
        min_workers = st.number_input("Minimum Active Workers", min_value=0, value=1)
        
        # Time range filter
        st.subheader("📅 Time Range")
        time_range = st.selectbox(
            "Historical Data Range",
            ["1 hour", "6 hours", "24 hours", "7 days", "30 days"],
            index=2
        )
    
    # Auto-refresh mechanism
    if auto_refresh:
        placeholder = st.empty()
        
        while True:
            with placeholder.container():
                display_dashboard(api_client, data_processor, realtime_service, dashboard, chart_renderer, table_renderer, selected_puzzles, time_range, min_workers)
            
            time.sleep(refresh_interval)
    else:
        display_dashboard(api_client, data_processor, realtime_service, dashboard, chart_renderer, table_renderer, selected_puzzles, time_range, min_workers)

def display_dashboard(api_client, data_processor, realtime_service, dashboard, chart_renderer, table_renderer, selected_puzzles, time_range, min_workers):
    """Display the main dashboard content"""
    
    try:
        # Show real-time indicator
        realtime_service.show_realtime_indicator()
        
        # Fetch real-time data
        with st.spinner("Loading pool statistics..."):
            pool_stats = api_client.get_pool_statistics()
            worker_data = api_client.get_worker_statistics()
            puzzle_info = api_client.get_puzzle_information()
            range_history = api_client.get_range_history(time_range)
            leaderboard_data = api_client.get_leaderboard()
        
        # Apply real-time updates if enabled
        if realtime_service.is_enabled():
            worker_data = realtime_service.simulate_worker_status_change(worker_data)
            
            # Simulate new range discovery
            new_discovery = realtime_service.simulate_new_range_found(probability=0.005)
        
        # Process the data
        processed_stats = data_processor.process_pool_stats(pool_stats)
        processed_workers = data_processor.process_worker_data(worker_data, min_workers)
        processed_puzzles = data_processor.process_puzzle_data(puzzle_info, selected_puzzles)
        
        # Display overview metrics
        dashboard.display_overview_metrics(processed_stats)
        
        # Main content in tabs
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs(["🌐 Live Pool", "📊 Pool Overview", "👥 All Workers", "🔧 My Workers", "🎯 Puzzles", "📈 Analytics", "🏆 Leaderboard", "🔍 Vanity Search", "☁️ Cloud Search"])
        
        with tab1:
            from components.real_pool_dashboard import RealPoolDashboard
            real_pool = RealPoolDashboard()
            real_pool.render()
        
        with tab2:
            display_pool_overview(chart_renderer, processed_stats, range_history)
        
        with tab3:
            display_worker_monitoring(table_renderer, chart_renderer, processed_workers)
        
        with tab4:
            display_my_workers(worker_data)
        
        with tab5:
            display_puzzle_information(dashboard, processed_puzzles)
        
        with tab6:
            display_analytics(chart_renderer, data_processor, realtime_service, range_history, worker_data)
        
        with tab7:
            display_leaderboard(table_renderer, leaderboard_data)
        
        with tab8:
            vanity_search_ui = VanitySearchUI()
            vanity_search_ui.render()
        
        with tab9:
            cloud_search_ui = CloudSearchUI()
            cloud_search_ui.render()
        
        # Last updated timestamp
        st.markdown(f"<div style='text-align: center; color: #9CA3AF; font-size: 0.8em; margin-top: 2rem;'>Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>", unsafe_allow_html=True)
        
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Please check your internet connection and try again.")

def display_pool_overview(chart_renderer, stats, history):
    """Display pool overview section"""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📊 Range Scanning Progress")
        chart_renderer.render_scanning_progress_chart(stats)
        
        st.subheader("🕒 Scanning History")
        chart_renderer.render_timeline_chart(history)
    
    with col2:
        st.subheader("🎯 Current Status")
        
        # Current puzzle status
        st.markdown(f"""
        <div class="metric-card">
            <h4>Active Puzzle</h4>
            <h2 style="color: #F59E0B;">{stats.get('current_puzzle', 'N/A')}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Total ranges scanned
        st.markdown(f"""
        <div class="metric-card">
            <h4>Total Ranges Scanned</h4>
            <h2 style="color: #10B981;">{format_number(stats.get('total_ranges', 0))}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Active workers
        st.markdown(f"""
        <div class="metric-card">
            <h4>Active Workers</h4>
            <h2 style="color: #3B82F6;">{stats.get('active_workers', 0)}</h2>
        </div>
        """, unsafe_allow_html=True)

def display_worker_monitoring(table_renderer, chart_renderer, workers):
    """Display worker monitoring section"""
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("👥 Worker Status Table")
        table_renderer.render_worker_table(workers)
    
    with col2:
        st.subheader("📊 Worker Performance")
        chart_renderer.render_worker_performance_chart(workers)
        
        st.subheader("🔥 Hash Rate Distribution")
        chart_renderer.render_hash_rate_distribution(workers)

def display_puzzle_information(dashboard, puzzles):
    """Display puzzle information section"""
    
    st.subheader("🎯 Puzzle Information Cards")
    
    # Display puzzle cards in a grid
    cols = st.columns(3)
    
    for i, puzzle in enumerate(puzzles):
        with cols[i % 3]:
            dashboard.display_puzzle_card(puzzle)

def display_analytics(chart_renderer, data_processor, realtime_service, history, workers):
    """Display analytics section"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Scan Distribution")
        chart_renderer.render_scan_distribution_chart(history)
        
        st.subheader("⏱️ Performance Trends")
        chart_renderer.render_performance_trends(history)
    
    with col2:
        st.subheader("🌍 Geographic Distribution")
        chart_renderer.render_geographic_distribution(workers)
        
        st.subheader("🔄 Pool Efficiency")
        chart_renderer.render_efficiency_metrics(history)
    
    # Real-time event feed
    st.markdown("---")
    realtime_service.show_event_feed(limit=15)

def display_my_workers(all_workers):
    """Display user's personal worker management section"""
    
    from components.auth_ui import AuthUI
    auth_ui = AuthUI()
    
    # Show worker management interface
    auth_ui.show_worker_management(all_workers)
    
    # Get and display user's worker statistics
    user_workers = auth_ui.get_user_worker_stats(all_workers)
    
    if user_workers:
        st.markdown("---")
        st.subheader("📊 My Workers Performance")
        
        # Display user worker stats
        total_hash_rate = sum(w.get('hash_rate', 0) for w in user_workers)
        total_ranges = sum(w.get('ranges_completed', 0) for w in user_workers)
        active_count = len([w for w in user_workers if w.get('status') == 'active'])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Active Workers", active_count)
        
        with col2:
            st.metric("Total Hash Rate", format_hash_rate(total_hash_rate))
        
        with col3:
            st.metric("Total Ranges Completed", format_number(total_ranges))
        
        # Worker details table
        st.subheader("Worker Details")
        
        from components.tables import TableRenderer
        table_renderer = TableRenderer()
        table_renderer.render_worker_table(user_workers)

def display_leaderboard(table_renderer, leaderboard):
    """Display leaderboard section"""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🏆 Top Contributors")
        table_renderer.render_leaderboard_table(leaderboard)
    
    with col2:
        st.subheader("📊 Contribution Stats")
        # Display contribution statistics
        if leaderboard:
            total_contribution = sum(user.get('contribution', 0) for user in leaderboard[:10])
            st.metric("Top 10 Total Contribution", format_number(total_contribution))
            
            avg_contribution = total_contribution / min(len(leaderboard), 10) if leaderboard else 0
            st.metric("Average Top 10 Contribution", format_number(avg_contribution))

if __name__ == "__main__":
    main()
