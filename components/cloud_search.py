import streamlit as st
from datetime import datetime
import time

class CloudSearchUI:
    """Cloud GPU Search Dashboard"""
    
    def __init__(self):
        if 'cloud_workers' not in st.session_state:
            st.session_state.cloud_workers = []
        if 'cloud_enabled' not in st.session_state:
            st.session_state.cloud_enabled = False
    
    def render(self):
        """Render cloud search interface"""
        
        st.markdown("### ☁️ Cloud GPU Search")
        
        # Cloud status
        self._render_cloud_status()
        
        st.markdown("---")
        
        # Worker management
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self._render_worker_list()
        
        with col2:
            self._render_worker_controls()
    
    def _render_cloud_status(self):
        """Render cloud status overview"""
        
        col1, col2, col3, col4 = st.columns(4)
        
        active_workers = sum(1 for w in st.session_state.cloud_workers if w['status'] == 'active')
        total_hash_rate = sum(w['hash_rate'] for w in st.session_state.cloud_workers if w['status'] == 'active')
        
        with col1:
            status_color = "🟢" if st.session_state.cloud_enabled else "🔴"
            st.metric(
                "Cloud Status",
                f"{status_color} {'Online' if st.session_state.cloud_enabled else 'Offline'}"
            )
        
        with col2:
            st.metric("Active Workers", active_workers)
        
        with col3:
            st.metric("Total Hash Rate", f"{total_hash_rate:,.0f} MH/s")
        
        with col4:
            cost = active_workers * 0.50  # $0.50 per worker per hour
            st.metric("Est. Cost/Hour", f"${cost:.2f}")
    
    def _render_worker_controls(self):
        """Render worker controls"""
        
        st.markdown("#### 🎛️ Worker Controls")
        
        # Enable/disable cloud
        cloud_toggle = st.toggle(
            "Enable Cloud Search",
            value=st.session_state.cloud_enabled,
            help="Use cloud GPU workers for faster searching"
        )
        
        if cloud_toggle != st.session_state.cloud_enabled:
            st.session_state.cloud_enabled = cloud_toggle
            st.rerun()
        
        st.markdown("---")
        
        # Add worker
        with st.form("add_worker_form"):
            st.subheader("Add Cloud Worker")
            
            gpu_type = st.selectbox(
                "GPU Type",
                ["NVIDIA RTX 4090", "NVIDIA RTX 3090", "NVIDIA A100", "NVIDIA H100"]
            )
            
            region = st.selectbox(
                "Region",
                ["US-East", "US-West", "EU-Central", "Asia-Pacific"]
            )
            
            if st.form_submit_button("➕ Add Worker", type="primary"):
                self._add_cloud_worker(gpu_type, region)
    
    def _add_cloud_worker(self, gpu_type, region):
        """Add a new cloud worker"""
        
        hash_rates = {
            "NVIDIA RTX 4090": 8000,
            "NVIDIA RTX 3090": 5500,
            "NVIDIA A100": 6500,
            "NVIDIA H100": 12000
        }
        
        worker = {
            'id': f"cloud_worker_{int(time.time())}",
            'gpu_type': gpu_type,
            'region': region,
            'status': 'initializing',
            'hash_rate': 0,
            'max_hash_rate': hash_rates[gpu_type],
            'addresses_checked': 0,
            'started_at': datetime.now(),
            'cost_per_hour': 0.50
        }
        
        st.session_state.cloud_workers.append(worker)
        
        # Simulate initialization
        time.sleep(0.5)
        worker['status'] = 'active'
        worker['hash_rate'] = worker['max_hash_rate']
        
        st.success(f"✅ Cloud worker added: {gpu_type} in {region}")
        st.rerun()
    
    def _render_worker_list(self):
        """Render list of cloud workers"""
        
        if not st.session_state.cloud_workers:
            st.info("No cloud workers deployed. Add workers to start cloud searching.")
            return
        
        st.markdown("#### 🖥️ Cloud Workers")
        
        for worker in st.session_state.cloud_workers:
            status_icon = {
                'active': '🟢',
                'initializing': '🟡',
                'stopped': '🔴',
                'error': '❌'
            }.get(worker['status'], '⚪')
            
            with st.container():
                st.markdown(f"""
                <div style="background: #1F2937; padding: 1rem; border-radius: 8px; 
                            margin-bottom: 0.5rem; border-left: 3px solid #F59E0B;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h5 style="color: #F59E0B; margin: 0;">{status_icon} {worker['gpu_type']}</h5>
                            <p style="color: #9CA3AF; margin: 0.25rem 0;">
                                Region: {worker['region']} | Hash Rate: {worker['hash_rate']:,.0f} MH/s
                            </p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    elapsed = (datetime.now() - worker['started_at']).total_seconds() / 3600
                    st.caption(f"⏱️ Runtime: {elapsed:.2f}h | Cost: ${elapsed * worker['cost_per_hour']:.2f}")
                
                with col2:
                    worker['addresses_checked'] += int(worker['hash_rate'] * 1000000 * 0.1)
                    st.caption(f"📊 Checked: {worker['addresses_checked']:,} addresses")
                
                with col3:
                    if worker['status'] == 'active':
                        if st.button("⏹️", key=f"stop_{worker['id']}", help="Stop worker"):
                            worker['status'] = 'stopped'
                            worker['hash_rate'] = 0
                            st.rerun()
                    else:
                        if st.button("▶️", key=f"start_{worker['id']}", help="Start worker"):
                            worker['status'] = 'active'
                            worker['hash_rate'] = worker['max_hash_rate']
                            st.rerun()
