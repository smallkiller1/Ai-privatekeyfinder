import streamlit as st
from datetime import datetime, timedelta
from typing import Union, Optional
import pandas as pd
import re

def format_number(num: Union[int, float], precision: int = 0) -> str:
    """Format large numbers with appropriate suffixes"""
    
    if not isinstance(num, (int, float)) or num == 0:
        return "0"
    
    # Handle negative numbers
    sign = "-" if num < 0 else ""
    num = abs(num)
    
    # Define suffixes
    suffixes = [
        (1_000_000_000_000_000_000, 'E'),  # Quintillion
        (1_000_000_000_000_000, 'P'),      # Quadrillion
        (1_000_000_000_000, 'T'),          # Trillion
        (1_000_000_000, 'B'),              # Billion
        (1_000_000, 'M'),                  # Million
        (1_000, 'K'),                      # Thousand
    ]
    
    for threshold, suffix in suffixes:
        if num >= threshold:
            formatted = num / threshold
            if precision > 0:
                return f"{sign}{formatted:.{precision}f}{suffix}"
            else:
                return f"{sign}{formatted:.0f}{suffix}"
    
    return f"{sign}{num:.{precision}f}"

def format_hash_rate(hash_rate: Union[int, float]) -> str:
    """Format hash rate with appropriate units"""
    
    if not isinstance(hash_rate, (int, float)) or hash_rate == 0:
        return "0 H/s"
    
    # Hash rate units
    units = [
        (1_000_000_000_000, 'TH/s'),  # Terahash
        (1_000_000_000, 'GH/s'),      # Gigahash
        (1_000_000, 'MH/s'),          # Megahash
        (1_000, 'KH/s'),              # Kilohash
    ]
    
    for threshold, unit in units:
        if hash_rate >= threshold:
            formatted = hash_rate / threshold
            return f"{formatted:.2f} {unit}"
    
    return f"{hash_rate:.2f} H/s"

def get_time_ago(timestamp: Union[str, datetime]) -> str:
    """Get human-readable time difference"""
    
    try:
        if isinstance(timestamp, str):
            # Try to parse ISO format
            if 'T' in timestamp:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            else:
                dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
        elif isinstance(timestamp, datetime):
            dt = timestamp
        else:
            return "Unknown"
        
        # Calculate time difference
        now = datetime.now()
        if dt.tzinfo is not None:
            # Handle timezone-aware datetime
            now = now.replace(tzinfo=dt.tzinfo)
        
        diff = now - dt
        
        # Format difference
        if diff.total_seconds() < 60:
            return "Just now"
        elif diff.total_seconds() < 3600:
            minutes = int(diff.total_seconds() / 60)
            return f"{minutes}m ago"
        elif diff.total_seconds() < 86400:
            hours = int(diff.total_seconds() / 3600)
            return f"{hours}h ago"
        else:
            days = diff.days
            return f"{days}d ago"
            
    except (ValueError, TypeError, AttributeError):
        return "Unknown"

def format_duration(seconds: Union[int, float]) -> str:
    """Format duration in seconds to human-readable format"""
    
    if not isinstance(seconds, (int, float)) or seconds <= 0:
        return "0s"
    
    # Convert to appropriate units
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.0f}m"
    elif seconds < 86400:
        hours = seconds / 3600
        return f"{hours:.1f}h"
    else:
        days = seconds / 86400
        return f"{days:.1f}d"

def format_hex_range(hex_value: str) -> str:
    """Format HEX range for display"""
    
    if not isinstance(hex_value, str):
        return "Unknown"
    
    # Clean hex value
    hex_clean = hex_value.upper().replace('0X', '')
    
    # Add spacing for readability
    if len(hex_clean) > 8:
        formatted = ' '.join([hex_clean[i:i+4] for i in range(0, len(hex_clean), 4)])
        return formatted
    
    return hex_clean

def validate_hex_address(address: str) -> bool:
    """Validate Bitcoin address format"""
    
    if not isinstance(address, str):
        return False
    
    # Basic Bitcoin address validation (simplified)
    if len(address) < 26 or len(address) > 35:
        return False
    
    # Check for valid characters
    valid_chars = re.match(r'^[123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz]+$', address)
    
    return bool(valid_chars)

def calculate_eta(current_progress: float, rate_per_hour: float) -> Optional[str]:
    """Calculate estimated time to completion"""
    
    if not isinstance(current_progress, (int, float)) or not isinstance(rate_per_hour, (int, float)):
        return None
    
    if rate_per_hour <= 0 or current_progress >= 100:
        return None
    
    remaining_progress = 100 - current_progress
    hours_remaining = remaining_progress / rate_per_hour
    
    if hours_remaining < 24:
        return f"{hours_remaining:.1f} hours"
    elif hours_remaining < 24 * 30:
        days = hours_remaining / 24
        return f"{days:.1f} days"
    elif hours_remaining < 24 * 365:
        months = hours_remaining / (24 * 30)
        return f"{months:.1f} months"
    else:
        years = hours_remaining / (24 * 365)
        return f"{years:.1f} years"

def get_status_color(status: str) -> str:
    """Get color code for status"""
    
    status_colors = {
        'active': '#10B981',
        'inactive': '#EF4444',
        'idle': '#F59E0B',
        'paused': '#F59E0B',
        'completed': '#6366F1',
        'error': '#EF4444',
        'unknown': '#6B7280'
    }
    
    return status_colors.get(status.lower(), status_colors['unknown'])

def format_bitcoin_amount(amount: Union[int, float]) -> str:
    """Format Bitcoin amount with proper precision"""
    
    if not isinstance(amount, (int, float)):
        return "0 BTC"
    
    if amount >= 1:
        return f"{amount:.8f} BTC"
    elif amount >= 0.001:
        return f"{amount:.6f} BTC"
    elif amount >= 0.000001:
        return f"{amount*1000:.3f} mBTC"
    else:
        return f"{amount*100000000:.0f} sat"

def create_progress_bar_html(progress: float, color: str = "#F59E0B") -> str:
    """Create HTML progress bar"""
    
    progress = max(0, min(100, progress))  # Clamp between 0 and 100
    
    return f"""
    <div style="background-color: #374151; border-radius: 10px; height: 20px; overflow: hidden; margin: 5px 0;">
        <div style="background-color: {color}; height: 100%; width: {progress}%; transition: width 0.3s ease;"></div>
    </div>
    <div style="text-align: center; font-size: 0.8em; color: #9CA3AF;">{progress:.2f}%</div>
    """

def safe_divide(numerator: Union[int, float], denominator: Union[int, float], default: Union[int, float] = 0) -> Union[int, float]:
    """Safely divide two numbers, returning default on division by zero"""
    
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default

def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string to maximum length with ellipsis"""
    
    if not isinstance(text, str):
        return str(text)
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."

@st.cache_data(ttl=300)  # Cache for 5 minutes
def cached_api_call(func, *args, **kwargs):
    """Cached wrapper for API calls"""
    return func(*args, **kwargs)

def display_error_message(error: Exception, context: str = ""):
    """Display formatted error message"""
    
    error_msg = str(error)
    
    if context:
        st.error(f"Error in {context}: {error_msg}")
    else:
        st.error(f"Error: {error_msg}")
    
    # Show additional debugging info in development
    with st.expander("Error Details"):
        st.text(f"Exception Type: {type(error).__name__}")
        st.text(f"Error Message: {error_msg}")
        if hasattr(error, '__traceback__') and error.__traceback__:
            import traceback
            st.code(traceback.format_exc())

def create_metric_card(title: str, value: str, delta: Optional[str] = None, color: str = "#F59E0B") -> str:
    """Create HTML metric card"""
    
    delta_html = ""
    if delta:
        delta_html = f'<div style="font-size: 0.8em; color: #9CA3AF; margin-top: 0.5rem;">{delta}</div>'
    
    return f"""
    <div style="background-color: #1F2937; padding: 1.5rem; border-radius: 12px; border-left: 4px solid {color}; margin-bottom: 1rem;">
        <div style="color: #9CA3AF; font-size: 0.9em; margin-bottom: 0.5rem;">{title}</div>
        <div style="color: {color}; font-size: 2em; font-weight: bold; margin-bottom: 0.5rem;">{value}</div>
        {delta_html}
    </div>
    """
