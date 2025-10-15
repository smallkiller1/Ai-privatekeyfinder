import os
import streamlit as st
from typing import Optional, Dict
import logging
import secrets
import hashlib

logger = logging.getLogger(__name__)

class ReplitAuth:
    """Replit Authentication Service - Auto-login for Replit users"""
    
    def __init__(self, auth_service):
        """Initialize with existing auth service for database operations"""
        self.auth_service = auth_service
        self.replit_user = os.getenv("REPLIT_USER", "")
        self.repl_id = os.getenv("REPL_ID", "")
        self.repl_owner = os.getenv("REPL_OWNER", "")
    
    def _generate_replit_password(self, username: str, repl_id: str) -> str:
        """Generate a unique password for Replit user based on username and repl_id"""
        # Create a deterministic but secure password based on username and repl_id
        combined = f"{username}:{repl_id}:replit_auth_v1"
        return hashlib.sha256(combined.encode()).hexdigest()
    
    def is_replit_environment(self) -> bool:
        """Check if running in Replit environment"""
        return bool(self.replit_user or self.repl_id)
    
    def get_replit_user_info(self) -> Optional[Dict]:
        """Get current Replit user information from environment"""
        if not self.is_replit_environment():
            return None
        
        return {
            'username': self.replit_user or f"replit_user_{self.repl_id[:8]}",
            'email': f"{self.replit_user}@replit.user" if self.replit_user else f"user@replit.{self.repl_id[:8]}",
            'source': 'replit_auth'
        }
    
    def auto_login(self, username_from_header: Optional[str] = None) -> tuple[bool, Optional[Dict], str]:
        """
        Automatically login Replit users (environment-based only)
        Args:
            username_from_header: DEPRECATED - Not used for security reasons
        Returns: (success, user_data, message)
        """
        if not self.is_replit_environment():
            return False, None, "Not in Replit environment"
        
        user_info = self.get_replit_user_info()
        if not user_info:
            return False, None, "Could not get Replit user info"
        
        # Always use environment variables (never trust headers)
        username = user_info['username']
        email = user_info['email']
        
        # Generate unique password for this Replit user
        unique_password = self._generate_replit_password(username, self.repl_id)
        
        # Try to login existing user
        success, user_data = self.auth_service.login_user(username, unique_password)
        
        if success and user_data:
            logger.info(f"Replit user auto-login successful: {username}")
            return True, user_data, f"Welcome back, {username}!"
        
        # User doesn't exist, create account automatically
        try:
            success, message = self.auth_service.register_user(
                username=username,
                email=email,
                password=unique_password
            )
            
            if success:
                # Now login the newly created user
                success, user_data = self.auth_service.login_user(username, unique_password)
                if success:
                    logger.info(f"New Replit user created and logged in: {username}")
                    return True, user_data, f"Welcome to Bitbill, {username}!"
            
            return False, None, "Failed to create Replit user account"
            
        except Exception as e:
            logger.error(f"Replit auto-login error: {str(e)}")
            return False, None, f"Auto-login error: {str(e)}"
    
    def check_auth_headers(self) -> Optional[Dict]:
        """
        Check for Replit auth headers (when available)
        This is for future compatibility with Replit's header-based auth
        """
        # Streamlit doesn't directly expose headers, but we can check session state
        # In production Replit deployments, headers might be available
        
        try:
            # Check if headers are passed via query params or session
            if hasattr(st, 'experimental_get_query_params'):
                params = st.experimental_get_query_params()
                if 'replit_user' in params:
                    return {
                        'username': params['replit_user'][0],
                        'source': 'replit_header'
                    }
        except:
            pass
        
        return None
    
    def get_display_name(self) -> str:
        """Get display name for current Replit user"""
        if self.replit_user:
            return f"@{self.replit_user}"
        return "Replit User"
    
    def is_repl_owner(self, username: str) -> bool:
        """Check if current user is the Repl owner"""
        return username == self.repl_owner or username == self.replit_user
