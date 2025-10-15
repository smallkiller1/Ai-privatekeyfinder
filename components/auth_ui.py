import streamlit as st
from services.auth_service import AuthService
from services.replit_auth import ReplitAuth

class AuthUI:
    """Authentication UI components"""
    
    def __init__(self):
        self.auth_service = AuthService()
        self.replit_auth = ReplitAuth(self.auth_service)
        
        # Initialize session state
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user_data' not in st.session_state:
            st.session_state.user_data = None
        if 'replit_auth_checked' not in st.session_state:
            st.session_state.replit_auth_checked = False
        
        # Auto-login with Replit Auth if available
        self._check_replit_auto_login()
    
    def _check_replit_auto_login(self):
        """
        Replit auto-login DISABLED for security reasons.
        
        Environment variables (REPLIT_USER, REPL_ID) are server-side and identical
        for all visitors, which would log everyone in as the owner. This is an
        authentication bypass vulnerability.
        
        Replit Auth requires cryptographically signed tokens per-request to verify
        individual user identity, which is not available in this implementation.
        """
        st.session_state.replit_auth_checked = True
        return
    
    def show_login_page(self):
        """Display login/signup page"""
        
        st.markdown("""
        <div class="main-header">
            <h1>₿ Bitbill Pool Dashboard</h1>
            <p>Please login or create an account to access your worker statistics</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Create tabs for login and signup
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
        
        with tab1:
            self._show_login_form()
        
        with tab2:
            self._show_signup_form()
    
    def _show_login_form(self):
        """Show login form"""
        
        with st.form("login_form"):
            st.subheader("Login to Your Account")
            
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            
            submit = st.form_submit_button("Login", type="primary")
            
            if submit:
                # Strip whitespace from inputs
                username = username.strip() if username else ""
                password = password.strip() if password else ""
                
                if not username or not password:
                    st.error("Please fill in all fields")
                else:
                    success, user_data = self.auth_service.login_user(username, password)
                    
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.user_data = user_data
                        st.success(f"Welcome back, {username}!")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
    
    def _show_signup_form(self):
        """Show signup form"""
        
        with st.form("signup_form"):
            st.subheader("Create New Account")
            
            username = st.text_input("Username", key="signup_username", 
                                    help="Choose a unique username (3-50 characters)")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password",
                                    help="Minimum 6 characters")
            password_confirm = st.text_input("Confirm Password", type="password", key="signup_password_confirm")
            
            submit = st.form_submit_button("Create Account", type="primary")
            
            if submit:
                # Validation
                if not username or not email or not password or not password_confirm:
                    st.error("Please fill in all fields")
                elif len(username) < 3 or len(username) > 50:
                    st.error("Username must be 3-50 characters")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters")
                elif password != password_confirm:
                    st.error("Passwords do not match")
                elif '@' not in email or '.' not in email:
                    st.error("Please enter a valid email address")
                else:
                    success, message = self.auth_service.register_user(username, email, password)
                    
                    if success:
                        st.success(message)
                        st.info("You can now login with your credentials")
                    else:
                        st.error(message)
    
    def show_user_sidebar(self):
        """Show user info and logout in sidebar"""
        
        if st.session_state.authenticated and st.session_state.user_data:
            user = st.session_state.user_data
            
            st.sidebar.markdown("---")
            st.sidebar.markdown(f"### 👤 {user['username']}")
            st.sidebar.markdown(f"📧 {user['email']}")
            
            # Get user stats
            stats = self.auth_service.get_user_stats(user['id'])
            
            if stats:
                st.sidebar.markdown("#### Your Stats")
                st.sidebar.metric("Ranges Completed", stats['total_ranges_completed'])
                st.sidebar.metric("Contribution Score", stats['contribution_score'])
            
            # Logout button
            if st.sidebar.button("🚪 Logout", type="primary"):
                st.session_state.authenticated = False
                st.session_state.user_data = None
                st.session_state.replit_auth_checked = False
                st.session_state.manually_logged_out = True  # Prevent auto-login loop
                st.rerun()
    
    def show_worker_management(self, available_workers):
        """Show worker management interface"""
        
        if not st.session_state.authenticated:
            st.warning("Please login to manage your workers")
            return
        
        user_id = st.session_state.user_data['id']
        
        st.subheader("👥 My Workers")
        
        # Get user's workers
        user_workers = self.auth_service.get_user_workers(user_id)
        user_worker_ids = [w['worker_id'] for w in user_workers]
        
        # Display user's workers
        if user_workers:
            cols = st.columns(3)
            for i, worker in enumerate(user_workers):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="metric-card">
                        <h4>{worker['worker_name']}</h4>
                        <small>ID: {worker['worker_id']}</small><br>
                        <small>Added: {worker['added_at'].strftime('%Y-%m-%d') if worker['added_at'] else 'N/A'}</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"Remove", key=f"remove_{worker['worker_id']}"):
                        if self.auth_service.remove_worker_from_user(user_id, worker['worker_id']):
                            st.success(f"Removed {worker['worker_name']}")
                            st.rerun()
        else:
            st.info("No workers added yet. Add workers from the pool to track your statistics.")
        
        # Add new worker
        st.markdown("---")
        st.subheader("➕ Add Worker")
        
        # Filter available workers (exclude already added ones)
        available_to_add = [w for w in available_workers if w.get('worker_id') not in user_worker_ids]
        
        if available_to_add:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                worker_options = {f"{w['worker_name']} ({w['worker_id']})": w for w in available_to_add}
                selected = st.selectbox("Select a worker from the pool", options=list(worker_options.keys()))
            
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Add Worker", type="primary"):
                    worker = worker_options[selected]
                    if self.auth_service.add_worker_to_user(
                        user_id, 
                        worker['worker_id'], 
                        worker['worker_name']
                    ):
                        st.success(f"Added {worker['worker_name']} to your account!")
                        st.rerun()
                    else:
                        st.error("Worker already added or error occurred")
        else:
            st.info("All available workers have been added to your account")
    
    def get_user_worker_stats(self, all_workers):
        """Get statistics for user's workers only"""
        
        if not st.session_state.authenticated:
            return []
        
        user_id = st.session_state.user_data['id']
        user_workers = self.auth_service.get_user_workers(user_id)
        user_worker_ids = [w['worker_id'] for w in user_workers]
        
        # Filter workers that belong to the user
        user_worker_data = [w for w in all_workers if w.get('worker_id') in user_worker_ids]
        
        return user_worker_data
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.authenticated
