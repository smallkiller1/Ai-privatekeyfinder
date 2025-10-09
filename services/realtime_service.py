import streamlit as st
from datetime import datetime, timedelta
import random
from typing import Dict, List

class RealtimeService:
    """Service for simulating real-time updates (WebSocket-like behavior)"""
    
    def __init__(self):
        self._init_realtime_state()
    
    def _init_realtime_state(self):
        """Initialize real-time update state"""
        if 'realtime_enabled' not in st.session_state:
            st.session_state.realtime_enabled = True
        
        if 'last_update' not in st.session_state:
            st.session_state.last_update = datetime.now()
        
        if 'update_events' not in st.session_state:
            st.session_state.update_events = []
        
        if 'worker_status_changes' not in st.session_state:
            st.session_state.worker_status_changes = {}
    
    def simulate_worker_status_change(self, workers: List[Dict]) -> List[Dict]:
        """Simulate random worker status changes for real-time effect"""
        
        if not workers:
            return workers
        
        # Randomly change worker status for some workers
        updated_workers = []
        
        for worker in workers:
            updated_worker = worker.copy()
            
            # 10% chance of status change
            if random.random() < 0.1:
                current_status = worker.get('status', 'idle')
                
                if current_status == 'active':
                    # 5% chance to go idle
                    if random.random() < 0.05:
                        updated_worker['status'] = 'idle'
                        updated_worker['hash_rate'] = 0
                        self._add_event(f"Worker {worker.get('worker_name')} went idle")
                elif current_status == 'idle':
                    # 30% chance to become active
                    if random.random() < 0.3:
                        updated_worker['status'] = 'active'
                        updated_worker['hash_rate'] = random.uniform(1000000, 8000000)
                        self._add_event(f"Worker {worker.get('worker_name')} is now active")
            
            # Update progress for active workers
            if updated_worker.get('status') == 'active':
                current_progress = updated_worker.get('progress', 0)
                updated_worker['progress'] = min(current_progress + random.uniform(0.1, 2.0), 100)
                
                # If progress reaches 100, complete the range
                if updated_worker['progress'] >= 100:
                    updated_worker['progress'] = 0
                    updated_worker['ranges_completed'] = updated_worker.get('ranges_completed', 0) + 1
                    self._add_event(f"Worker {worker.get('worker_name')} completed a range!")
            
            updated_workers.append(updated_worker)
        
        return updated_workers
    
    def _add_event(self, event: str):
        """Add an event to the event log"""
        if len(st.session_state.update_events) > 50:
            st.session_state.update_events.pop(0)
        
        st.session_state.update_events.append({
            'timestamp': datetime.now(),
            'event': event
        })
    
    def get_recent_events(self, limit: int = 10) -> List[Dict]:
        """Get recent update events"""
        return st.session_state.update_events[-limit:]
    
    def simulate_new_range_found(self, probability: float = 0.001) -> Dict:
        """Simulate a new range discovery"""
        
        if random.random() < probability:
            event = {
                'timestamp': datetime.now(),
                'type': 'range_found',
                'worker_id': f'worker_{random.randint(1, 15)}',
                'range_hex': hex(random.randint(0, 2**68))[2:].upper().zfill(17),
                'puzzle_number': random.choice([66, 68, 69, 72])
            }
            
            self._add_event(f"🎉 New range discovered by {event['worker_id']}!")
            return event
        
        return None
    
    def get_live_metrics(self, workers: List[Dict]) -> Dict:
        """Calculate live metrics from worker data"""
        
        active_workers = [w for w in workers if w.get('status') == 'active']
        
        total_hash_rate = sum(w.get('hash_rate', 0) for w in active_workers)
        avg_progress = sum(w.get('progress', 0) for w in active_workers) / len(active_workers) if active_workers else 0
        total_ranges = sum(w.get('ranges_completed', 0) for w in workers)
        
        return {
            'active_count': len(active_workers),
            'total_hash_rate': total_hash_rate,
            'avg_progress': avg_progress,
            'total_ranges_completed': total_ranges,
            'last_update': datetime.now()
        }
    
    def show_realtime_indicator(self):
        """Show real-time status indicator"""
        
        if st.session_state.realtime_enabled:
            st.markdown("""
            <div style="display: flex; align-items: center; padding: 0.5rem; background-color: #1F2937; border-radius: 8px; margin-bottom: 1rem;">
                <div style="width: 10px; height: 10px; background-color: #10B981; border-radius: 50%; margin-right: 10px; animation: pulse 2s infinite;"></div>
                <span style="color: #10B981;">Live Updates Active</span>
            </div>
            <style>
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.5; }
            }
            </style>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="display: flex; align-items: center; padding: 0.5rem; background-color: #1F2937; border-radius: 8px; margin-bottom: 1rem;">
                <div style="width: 10px; height: 10px; background-color: #6B7280; border-radius: 50%; margin-right: 10px;"></div>
                <span style="color: #6B7280;">Live Updates Paused</span>
            </div>
            """, unsafe_allow_html=True)
    
    def show_event_feed(self, limit: int = 10):
        """Display real-time event feed"""
        
        events = self.get_recent_events(limit)
        
        if events:
            st.subheader("📡 Live Event Feed")
            
            for event in reversed(events):
                timestamp = event['timestamp'].strftime('%H:%M:%S')
                st.markdown(f"""
                <div style="padding: 0.5rem; margin: 0.3rem 0; background-color: #1F2937; border-left: 3px solid #F59E0B; border-radius: 4px;">
                    <span style="color: #9CA3AF; font-size: 0.8em;">{timestamp}</span> - 
                    <span style="color: #F9FAFB;">{event['event']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No recent events")
    
    def toggle_realtime(self):
        """Toggle real-time updates"""
        st.session_state.realtime_enabled = not st.session_state.realtime_enabled
    
    def is_enabled(self) -> bool:
        """Check if real-time updates are enabled"""
        return st.session_state.realtime_enabled
