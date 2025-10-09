import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, List
import numpy as np
from datetime import datetime, timedelta

class ChartRenderer:
    """Component for rendering interactive charts"""
    
    def __init__(self):
        self.color_palette = {
            'primary': '#F59E0B',
            'secondary': '#3B82F6',
            'success': '#10B981',
            'warning': '#F59E0B',
            'danger': '#EF4444',
            'background': '#111827',
            'surface': '#1F2937'
        }
    
    def render_scanning_progress_chart(self, stats: Dict):
        """Render scanning progress chart"""
        
        total_ranges = stats.get('total_ranges', 1)
        scanned_ranges = stats.get('scanned_ranges', 0)
        remaining_ranges = total_ranges - scanned_ranges
        
        # Create donut chart for progress
        fig = go.Figure(data=[go.Pie(
            labels=['Scanned', 'Remaining'],
            values=[scanned_ranges, remaining_ranges],
            hole=0.6,
            marker_colors=[self.color_palette['success'], self.color_palette['surface']],
            textfont_size=14,
            textfont_color='white'
        )])
        
        # Add center text
        completion_percentage = (scanned_ranges / total_ranges * 100) if total_ranges > 0 else 0
        
        fig.add_annotation(
            text=f"<b>{completion_percentage:.4f}%</b><br>Complete",
            x=0.5, y=0.5,
            font_size=20,
            font_color=self.color_palette['primary'],
            showarrow=False
        )
        
        fig.update_layout(
            title="Overall Scanning Progress",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.1,
                xanchor="center",
                x=0.5
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_timeline_chart(self, history_data: List[Dict]):
        """Render scanning timeline chart"""
        
        if not history_data:
            st.info("No scanning history data available")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(history_data)
        
        if df.empty:
            st.info("No scanning history data to display")
            return
        
        # Ensure timestamp column exists
        if 'timestamp' not in df.columns:
            df['timestamp'] = pd.date_range(start=datetime.now() - timedelta(hours=24), periods=len(df), freq='H')
        else:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Group by hour for aggregation
        df['hour'] = df['timestamp'].dt.floor('h')
        hourly_stats = df.groupby('hour').agg({
            'range_hex': 'count',
            'hash_rate': 'mean'
        }).reset_index()
        
        hourly_stats.rename(columns={
            'range_hex': 'ranges_per_hour',
            'hash_rate': 'avg_hash_rate'
        }, inplace=True)
        
        # Create subplot with secondary y-axis
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Add ranges per hour
        fig.add_trace(
            go.Bar(
                x=hourly_stats['hour'],
                y=hourly_stats['ranges_per_hour'],
                name="Ranges/Hour",
                marker_color=self.color_palette['primary'],
                opacity=0.8
            ),
            secondary_y=False,
        )
        
        # Add average hash rate
        if 'avg_hash_rate' in hourly_stats.columns and hourly_stats['avg_hash_rate'].sum() > 0:
            fig.add_trace(
                go.Scatter(
                    x=hourly_stats['hour'],
                    y=hourly_stats['avg_hash_rate'],
                    mode='lines+markers',
                    name="Avg Hash Rate",
                    line=dict(color=self.color_palette['secondary'], width=3),
                    marker=dict(size=6)
                ),
                secondary_y=True,
            )
        
        # Update layout
        fig.update_layout(
            title="Scanning Activity Over Time",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(
                title="Time",
                gridcolor='#374151',
                color='white'
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.2,
                xanchor="center",
                x=0.5
            )
        )
        
        # Set y-axes titles
        fig.update_yaxes(title_text="Ranges Scanned", secondary_y=False, color='white', gridcolor='#374151')
        fig.update_yaxes(title_text="Hash Rate", secondary_y=True, color='white')
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_worker_performance_chart(self, workers: List[Dict]):
        """Render worker performance chart"""
        
        if not workers:
            st.info("No worker data available")
            return
        
        # Prepare data
        df = pd.DataFrame(workers)
        
        if df.empty or 'hash_rate' not in df.columns:
            st.info("No worker performance data to display")
            return
        
        # Sort by hash rate and take top 20
        df_sorted = df.nlargest(20, 'hash_rate')
        
        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=df_sorted['worker_name'],
                y=df_sorted['hash_rate'],
                marker_color=self.color_palette['primary'],
                text=df_sorted['hash_rate'].apply(lambda x: f"{x:.2f}"),
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title="Top Worker Performance (Hash Rate)",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(
                title="Worker Name",
                tickangle=45,
                color='white',
                gridcolor='#374151'
            ),
            yaxis=dict(
                title="Hash Rate",
                color='white',
                gridcolor='#374151'
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_hash_rate_distribution(self, workers: List[Dict]):
        """Render hash rate distribution chart"""
        
        if not workers:
            st.info("No worker data available")
            return
        
        df = pd.DataFrame(workers)
        
        if df.empty or 'hash_rate' not in df.columns:
            st.info("No hash rate data to display")
            return
        
        # Filter out zero hash rates
        hash_rates = df[df['hash_rate'] > 0]['hash_rate'].tolist()
        
        if not hash_rates:
            st.info("No active workers with hash rate data")
            return
        
        # Create histogram
        fig = go.Figure(data=[
            go.Histogram(
                x=hash_rates,
                nbinsx=20,
                marker_color=self.color_palette['secondary'],
                opacity=0.8
            )
        ])
        
        fig.update_layout(
            title="Hash Rate Distribution",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(
                title="Hash Rate",
                color='white',
                gridcolor='#374151'
            ),
            yaxis=dict(
                title="Number of Workers",
                color='white',
                gridcolor='#374151'
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_scan_distribution_chart(self, history_data: List[Dict]):
        """Render scan distribution chart"""
        
        if not history_data:
            st.info("No scan distribution data available")
            return
        
        df = pd.DataFrame(history_data)
        
        if df.empty:
            st.info("No scan data to display")
            return
        
        # Group by puzzle number if available
        if 'puzzle_number' in df.columns:
            puzzle_distribution = df.groupby('puzzle_number').size().to_frame(name='count').reset_index()
            
            fig = go.Figure(data=[
                go.Pie(
                    labels=puzzle_distribution['puzzle_number'].apply(lambda x: f"Puzzle {x}"),
                    values=puzzle_distribution['count'],
                    marker_colors=px.colors.qualitative.Set3
                )
            ])
            
            fig.update_layout(
                title="Scan Distribution by Puzzle",
                title_font_color='white',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No puzzle distribution data available")
    
    def render_performance_trends(self, history_data: List[Dict]):
        """Render performance trends chart"""
        
        if not history_data:
            st.info("No performance trend data available")
            return
        
        df = pd.DataFrame(history_data)
        
        if df.empty:
            st.info("No performance data to display")
            return
        
        # Ensure timestamp column
        if 'timestamp' not in df.columns:
            df['timestamp'] = pd.date_range(start=datetime.now() - timedelta(hours=24), periods=len(df), freq='H')
        else:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Calculate rolling averages
        df = df.sort_values('timestamp')
        df['hash_rate_ma'] = df['hash_rate'].rolling(window=5, min_periods=1).mean() if 'hash_rate' in df.columns else 0
        
        fig = go.Figure()
        
        # Add hash rate trend
        if 'hash_rate' in df.columns and df['hash_rate'].sum() > 0:
            fig.add_trace(go.Scatter(
                x=df['timestamp'],
                y=df['hash_rate_ma'],
                mode='lines',
                name='Hash Rate Trend',
                line=dict(color=self.color_palette['primary'], width=2)
            ))
        
        fig.update_layout(
            title="Performance Trends",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(
                title="Time",
                color='white',
                gridcolor='#374151'
            ),
            yaxis=dict(
                title="Hash Rate",
                color='white',
                gridcolor='#374151'
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_geographic_distribution(self, workers: List[Dict]):
        """Render geographic distribution of workers"""
        
        if not workers:
            st.info("No geographic data available")
            return
        
        df = pd.DataFrame(workers)
        
        if df.empty or 'location' not in df.columns:
            st.info("No location data to display")
            return
        
        # Count by location
        location_counts = df['location'].value_counts().reset_index(name='count')
        location_counts.columns = ['location', 'count']
        
        # Filter out unknown locations
        location_counts = location_counts[location_counts['location'] != 'Unknown']
        
        if location_counts.empty:
            st.info("No geographic data available")
            return
        
        fig = go.Figure(data=[
            go.Bar(
                x=location_counts['location'],
                y=location_counts['count'],
                marker_color=self.color_palette['success']
            )
        ])
        
        fig.update_layout(
            title="Worker Geographic Distribution",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white',
            xaxis=dict(
                title="Location",
                tickangle=45,
                color='white',
                gridcolor='#374151'
            ),
            yaxis=dict(
                title="Number of Workers",
                color='white',
                gridcolor='#374151'
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def render_efficiency_metrics(self, history_data: List[Dict]):
        """Render pool efficiency metrics"""
        
        if not history_data:
            st.info("No efficiency data available")
            return
        
        # Create synthetic efficiency data based on scan history
        df = pd.DataFrame(history_data)
        
        if df.empty:
            st.info("No efficiency data to display")
            return
        
        # Calculate efficiency metrics
        if 'scan_time' in df.columns and df['scan_time'].sum() > 0:
            avg_scan_time = df['scan_time'].mean()
            efficiency_score = max(0, 100 - (avg_scan_time / 3600 * 10))  # Rough efficiency calculation
        else:
            efficiency_score = 75  # Default efficiency
        
        # Create gauge chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = efficiency_score,
            delta = {'reference': 80},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': self.color_palette['primary']},
                'steps': [
                    {'range': [0, 50], 'color': self.color_palette['danger']},
                    {'range': [50, 80], 'color': self.color_palette['warning']},
                    {'range': [80, 100], 'color': self.color_palette['success']}
                ],
                'threshold': {
                    'line': {'color': "white", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            title="Pool Efficiency Score",
            title_font_color='white',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
