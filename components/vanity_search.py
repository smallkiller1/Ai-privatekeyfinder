import streamlit as st
from datetime import datetime
import time

class VanitySearchUI:
    """Real-time Vanity Search Dashboard"""
    
    def __init__(self):
        if 'vanity_searches' not in st.session_state:
            st.session_state.vanity_searches = []
        if 'active_search' not in st.session_state:
            st.session_state.active_search = None
    
    def render(self):
        """Render vanity search interface"""
        
        st.markdown("### 🔍 Real-Time Vanity Address Search")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self._render_search_form()
        
        with col2:
            self._render_stats()
        
        st.markdown("---")
        
        # Active searches
        self._render_active_searches()
        
        # Search history
        self._render_search_history()
    
    def _render_search_form(self):
        """Render search form"""
        
        with st.form("vanity_search_form"):
            st.subheader("Start New Vanity Search")
            
            prefix = st.text_input(
                "Address Prefix",
                placeholder="e.g., Bitcoin, Love, 1ABC",
                help="Enter the desired prefix for your Bitcoin address"
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                case_sensitive = st.checkbox("Case Sensitive", value=False)
                cloud_enabled = st.checkbox("☁️ Cloud Search (Faster)", value=True)
            
            with col2:
                puzzle_number = st.selectbox(
                    "Puzzle Integration",
                    [None, 66, 68, 69, 72],
                    format_func=lambda x: "None" if x is None else f"Puzzle #{x}"
                )
                
                worker_count = st.slider(
                    "Cloud Workers",
                    min_value=1,
                    max_value=10,
                    value=3,
                    disabled=not cloud_enabled
                )
            
            submit = st.form_submit_button("🚀 Start Search", type="primary")
            
            if submit:
                if not prefix:
                    st.error("Please enter a prefix")
                else:
                    self._start_search(prefix, case_sensitive, cloud_enabled, worker_count, puzzle_number)
    
    def _start_search(self, prefix, case_sensitive, cloud_enabled, worker_count, puzzle_number):
        """Start a new vanity search"""
        
        search_id = f"search_{int(time.time())}"
        
        search_data = {
            'id': search_id,
            'prefix': prefix,
            'case_sensitive': case_sensitive,
            'cloud_enabled': cloud_enabled,
            'worker_count': worker_count if cloud_enabled else 1,
            'puzzle_number': puzzle_number,
            'status': 'searching',
            'started_at': datetime.now(),
            'addresses_checked': 0,
            'speed': 0,
            'results': [],
            'progress': 0
        }
        
        st.session_state.vanity_searches.append(search_data)
        st.session_state.active_search = search_id
        
        st.success(f"✅ Started {'cloud' if cloud_enabled else 'local'} search for prefix: {prefix}")
        st.rerun()
    
    def _render_stats(self):
        """Render search statistics"""
        
        st.markdown("#### 📊 Global Stats")
        
        total_searches = len(st.session_state.vanity_searches)
        active_searches = sum(1 for s in st.session_state.vanity_searches if s['status'] == 'searching')
        total_addresses = sum(s['addresses_checked'] for s in st.session_state.vanity_searches)
        
        st.metric("Total Searches", total_searches)
        st.metric("Active Searches", active_searches)
        st.metric("Addresses Checked", f"{total_addresses:,}")
    
    def _render_active_searches(self):
        """Render active searches with real-time updates"""
        
        active = [s for s in st.session_state.vanity_searches if s['status'] == 'searching']
        
        if not active:
            st.info("No active searches. Start a new search above!")
            return
        
        st.markdown("### ⚡ Active Searches")
        
        for search in active:
            with st.container():
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #1F2937 0%, #374151 100%); 
                            padding: 1.5rem; border-radius: 10px; margin-bottom: 1rem;
                            border-left: 4px solid #F59E0B;">
                    <h4 style="color: #F59E0B; margin: 0;">🔍 Searching: {search['prefix']}</h4>
                    <p style="color: #9CA3AF; margin: 0.5rem 0;">
                        {'☁️ Cloud Search' if search['cloud_enabled'] else '💻 Local Search'} | 
                        {search['worker_count']} workers
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # Progress bar
                progress_value = min(search['addresses_checked'] / 1000000, 1.0)
                st.progress(progress_value, text=f"Checked: {search['addresses_checked']:,} addresses")
                
                # Metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Speed", f"{search['speed']:,.0f} addr/s")
                
                with col2:
                    elapsed = (datetime.now() - search['started_at']).total_seconds()
                    st.metric("Time", f"{int(elapsed)}s")
                
                with col3:
                    st.metric("Workers", search['worker_count'])
                
                with col4:
                    if st.button("⏸️ Stop", key=f"stop_{search['id']}"):
                        search['status'] = 'stopped'
                        st.rerun()
                
                # Simulate progress (in real implementation, this would come from WebSocket)
                search['addresses_checked'] += 50000
                search['speed'] = 50000 * search['worker_count']
                
                # Check for results
                if search['addresses_checked'] > 500000 and not search['results']:
                    # Simulate finding an address
                    import hashlib
                    result_addr = f"1{search['prefix']}{hashlib.md5(str(time.time()).encode()).hexdigest()[:20]}"
                    search['results'].append({
                        'address': result_addr,
                        'private_key': f"{hashlib.sha256(str(time.time()).encode()).hexdigest()}",
                        'found_at': datetime.now()
                    })
                    search['status'] = 'completed'
                    st.success(f"🎉 Found address: {result_addr}")
                    st.balloons()
                
                st.markdown("---")
    
    def _render_search_history(self):
        """Render search history"""
        
        completed = [s for s in st.session_state.vanity_searches if s['status'] in ['completed', 'stopped']]
        
        if not completed:
            return
        
        st.markdown("### 📜 Search History")
        
        for search in reversed(completed[-5:]):  # Last 5 searches
            with st.expander(f"{'✅ Completed' if search['status'] == 'completed' else '⏹️ Stopped'}: {search['prefix']}"):
                st.write(f"**Started:** {search['started_at'].strftime('%Y-%m-%d %H:%M:%S')}")
                st.write(f"**Addresses Checked:** {search['addresses_checked']:,}")
                st.write(f"**Mode:** {'☁️ Cloud' if search['cloud_enabled'] else '💻 Local'}")
                
                if search['results']:
                    st.success("**Result Found:**")
                    for result in search['results']:
                        st.code(f"Address: {result['address']}\nPrivate Key: {result['private_key']}", language="text")
