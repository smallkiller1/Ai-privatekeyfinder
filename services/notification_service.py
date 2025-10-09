import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random

class NotificationService:
    """Service for managing notifications and alerts"""
    
    def __init__(self):
        self._init_notification_state()
    
    def _init_notification_state(self):
        """Initialize notification state"""
        if 'notifications' not in st.session_state:
            st.session_state.notifications = []
        
        if 'notification_settings' not in st.session_state:
            st.session_state.notification_settings = {
                'worker_offline': True,
                'worker_online': True,
                'range_completed': True,
                'high_hash_rate': True,
                'low_efficiency': True,
                'key_discovery': True
            }
    
    def add_notification(self, notification_type: str, title: str, message: str, priority: str = 'info'):
        """Add a new notification"""
        
        notification = {
            'id': len(st.session_state.notifications) + 1,
            'type': notification_type,
            'title': title,
            'message': message,
            'priority': priority,  # info, warning, error, success
            'timestamp': datetime.now(),
            'read': False
        }
        
        st.session_state.notifications.insert(0, notification)
        
        # Keep only last 100 notifications
        if len(st.session_state.notifications) > 100:
            st.session_state.notifications = st.session_state.notifications[:100]
    
    def check_worker_alerts(self, workers: List[Dict]):
        """Check worker status and generate alerts"""
        
        for worker in workers:
            worker_id = worker.get('worker_id')
            worker_name = worker.get('worker_name')
            status = worker.get('status')
            hash_rate = worker.get('hash_rate', 0)
            
            # Worker offline alert
            if status == 'idle' and st.session_state.notification_settings.get('worker_offline'):
                if random.random() < 0.05:  # 5% chance to trigger
                    self.add_notification(
                        'worker_offline',
                        f'Worker Offline: {worker_name}',
                        f'Worker {worker_name} ({worker_id}) has gone offline',
                        'warning'
                    )
            
            # High hash rate achievement
            if hash_rate > 7000000 and st.session_state.notification_settings.get('high_hash_rate'):
                if random.random() < 0.03:  # 3% chance
                    self.add_notification(
                        'high_hash_rate',
                        f'High Performance: {worker_name}',
                        f'Worker {worker_name} achieved {hash_rate/1000000:.2f} MH/s',
                        'success'
                    )
    
    def check_pool_alerts(self, stats: Dict):
        """Check pool statistics and generate alerts"""
        
        efficiency = stats.get('pool_efficiency', 0)
        
        # Low efficiency alert
        if efficiency < 60 and st.session_state.notification_settings.get('low_efficiency'):
            if random.random() < 0.02:
                self.add_notification(
                    'low_efficiency',
                    'Pool Efficiency Warning',
                    f'Pool efficiency dropped to {efficiency:.1f}%',
                    'warning'
                )
    
    def simulate_key_discovery(self):
        """Simulate a key discovery notification (rare event)"""
        
        if random.random() < 0.001 and st.session_state.notification_settings.get('key_discovery'):
            puzzles = [66, 68, 69, 72]
            puzzle = random.choice(puzzles)
            
            self.add_notification(
                'key_discovery',
                '🎉 KEY DISCOVERED!',
                f'A private key was found for Puzzle {puzzle}!',
                'success'
            )
    
    def get_notifications(self, limit: Optional[int] = None, unread_only: bool = False) -> List[Dict]:
        """Get notifications"""
        
        notifications = st.session_state.notifications
        
        if unread_only:
            notifications = [n for n in notifications if not n.get('read', False)]
        
        if limit:
            notifications = notifications[:limit]
        
        return notifications
    
    def mark_as_read(self, notification_id: int):
        """Mark notification as read"""
        
        for notification in st.session_state.notifications:
            if notification.get('id') == notification_id:
                notification['read'] = True
                break
    
    def mark_all_as_read(self):
        """Mark all notifications as read"""
        
        for notification in st.session_state.notifications:
            notification['read'] = True
    
    def clear_all(self):
        """Clear all notifications"""
        st.session_state.notifications = []
    
    def show_notification_panel(self):
        """Display notification panel"""
        
        unread_count = len([n for n in st.session_state.notifications if not n.get('read', False)])
        
        st.subheader(f"🔔 Notifications {f'({unread_count})' if unread_count > 0 else ''}")
        
        # Action buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Mark All Read"):
                self.mark_all_as_read()
                st.rerun()
        
        with col2:
            if st.button("Clear All"):
                self.clear_all()
                st.rerun()
        
        # Display notifications
        notifications = self.get_notifications(limit=20)
        
        if not notifications:
            st.info("No notifications")
            return
        
        for notification in notifications:
            priority = notification.get('priority', 'info')
            read = notification.get('read', False)
            
            # Color based on priority
            colors = {
                'info': '#3B82F6',
                'warning': '#F59E0B',
                'error': '#EF4444',
                'success': '#10B981'
            }
            
            color = colors.get(priority, '#6B7280')
            opacity = '0.5' if read else '1'
            
            timestamp = notification['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
            
            st.markdown(f"""
            <div style="background-color: #1F2937; border-left: 4px solid {color}; padding: 1rem; 
                        margin: 0.5rem 0; border-radius: 4px; opacity: {opacity};">
                <div style="display: flex; justify-content: space-between; align-items: start;">
                    <div>
                        <strong style="color: {color};">{notification['title']}</strong>
                        <p style="margin: 0.5rem 0; color: #F9FAFB;">{notification['message']}</p>
                        <small style="color: #9CA3AF;">{timestamp}</small>
                    </div>
                    {'<span style="color: #F59E0B;">●</span>' if not read else ''}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def show_notification_settings(self):
        """Display notification settings"""
        
        st.subheader("⚙️ Notification Settings")
        
        st.session_state.notification_settings['worker_offline'] = st.checkbox(
            "Worker Offline Alerts",
            value=st.session_state.notification_settings.get('worker_offline', True)
        )
        
        st.session_state.notification_settings['worker_online'] = st.checkbox(
            "Worker Online Alerts",
            value=st.session_state.notification_settings.get('worker_online', True)
        )
        
        st.session_state.notification_settings['range_completed'] = st.checkbox(
            "Range Completed Alerts",
            value=st.session_state.notification_settings.get('range_completed', True)
        )
        
        st.session_state.notification_settings['high_hash_rate'] = st.checkbox(
            "High Hash Rate Achievements",
            value=st.session_state.notification_settings.get('high_hash_rate', True)
        )
        
        st.session_state.notification_settings['low_efficiency'] = st.checkbox(
            "Low Efficiency Warnings",
            value=st.session_state.notification_settings.get('low_efficiency', True)
        )
        
        st.session_state.notification_settings['key_discovery'] = st.checkbox(
            "Key Discovery Alerts",
            value=st.session_state.notification_settings.get('key_discovery', True)
        )
    
    def get_unread_count(self) -> int:
        """Get count of unread notifications"""
        return len([n for n in st.session_state.notifications if not n.get('read', False)])
