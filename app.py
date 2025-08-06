"""
Vehicle Registration Dashboard - Main Application

A comprehensive dashboard for analyzing vehicle registration data with investor insights.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_processor import VehicleDataProcessor
from visualizations import (
    create_trend_chart,
    create_category_comparison_chart,
    create_manufacturer_chart,
    create_growth_chart,
    create_market_share_chart,
    create_heatmap_chart,
    create_dashboard_summary
)
from utils import format_number, get_color_for_growth


# Page configuration
st.set_page_config(
    page_title="Vehicle Registration Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .growth-positive {
        color: #00FF00;
        font-weight: bold;
    }
    .growth-negative {
        color: #FF0000;
        font-weight: bold;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">🚗 Vehicle Registration Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("### Investor-Focused Analysis of Vehicle Registration Data")
    
    # Initialize data processor
    @st.cache_data
    def load_data():
        """Load and cache data."""
        processor = VehicleDataProcessor()
        data = processor.load_data()
        processor.process_data()
        return processor
    
    processor = load_data()
    
    # Sidebar for filters
    st.sidebar.header("📊 Dashboard Filters")
    
    # Date range selection
    st.sidebar.subheader("📅 Date Range")
    min_date = processor.processed_data['date'].min()
    max_date = processor.processed_data['date'].max()
    
    start_date = st.sidebar.date_input(
        "Start Date",
        value=min_date,
        min_value=min_date,
        max_value=max_date
    )
    
    end_date = st.sidebar.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )
    
    # Vehicle category filter
    st.sidebar.subheader("🚙 Vehicle Category")
    categories = ['All'] + list(processor.processed_data['vehicle_category'].unique())
    selected_category = st.sidebar.selectbox(
        "Select Category",
        categories,
        index=0
    )
    
    # Manufacturer filter
    st.sidebar.subheader("🏭 Manufacturer")
    if selected_category == 'All':
        manufacturers = ['All'] + list(processor.processed_data['manufacturer'].unique())
    else:
        category_data = processor.processed_data[processor.processed_data['vehicle_category'] == selected_category]
        manufacturers = ['All'] + list(category_data['manufacturer'].unique())
    
    selected_manufacturer = st.sidebar.selectbox(
        "Select Manufacturer",
        manufacturers,
        index=0
    )
    
    # Convert dates to string format
    start_date_str = start_date.strftime('%Y-%m-%d')
    end_date_str = end_date.strftime('%Y-%m-%d')
    
    # Apply filters
    category_filter = None if selected_category == 'All' else selected_category
    manufacturer_filter = None if selected_manufacturer == 'All' else selected_manufacturer
    
    # Main content
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Overview", 
        "🚗 Category Analysis", 
        "🏭 Manufacturer Analysis", 
        "📊 Growth Analysis", 
        "🎯 Market Share"
    ])
    
    with tab1:
        st.header("📈 Dashboard Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_registrations = processor.processed_data[
                (processor.processed_data['date'] >= pd.to_datetime(start_date_str)) &
                (processor.processed_data['date'] <= pd.to_datetime(end_date_str))
            ]['registrations'].sum()
            
            st.metric(
                label="Total Registrations",
                value=format_number(total_registrations),
                delta=None
            )
        
        with col2:
            avg_registrations = processor.processed_data[
                (processor.processed_data['date'] >= pd.to_datetime(start_date_str)) &
                (processor.processed_data['date'] <= pd.to_datetime(end_date_str))
            ]['registrations'].mean()
            
            st.metric(
                label="Average Registrations",
                value=format_number(avg_registrations),
                delta=None
            )
        
        with col3:
            unique_manufacturers = processor.processed_data[
                (processor.processed_data['date'] >= pd.to_datetime(start_date_str)) &
                (processor.processed_data['date'] <= pd.to_datetime(end_date_str))
            ]['manufacturer'].nunique()
            
            st.metric(
                label="Unique Manufacturers",
                value=unique_manufacturers,
                delta=None
            )
        
        with col4:
            data_points = len(processor.processed_data[
                (processor.processed_data['date'] >= pd.to_datetime(start_date_str)) &
                (processor.processed_data['date'] <= pd.to_datetime(end_date_str))
            ])
            
            st.metric(
                label="Data Points",
                value=data_points,
                delta=None
            )
        
        # Trend chart
        st.subheader("📈 Registration Trends")
        trend_data = processor.get_trend_data(
            category=category_filter,
            manufacturer=manufacturer_filter,
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        if not trend_data.empty:
            trend_fig = create_trend_chart(trend_data, "Registration Trends Over Time")
            st.plotly_chart(trend_fig, use_container_width=True)
        else:
            st.warning("No data available for the selected filters.")
        
        # Category comparison
        st.subheader("🚗 Vehicle Category Comparison")
        category_summary = processor.get_category_summary(
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        if not category_summary.empty:
            category_fig = create_category_comparison_chart(category_summary)
            st.plotly_chart(category_fig, use_container_width=True)
        else:
            st.warning("No category data available for the selected filters.")
    
    with tab2:
        st.header("🚗 Vehicle Category Analysis")
        
        # Category-wise breakdown
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Category Performance")
            category_summary = processor.get_category_summary(
                start_date=start_date_str,
                end_date=end_date_str
            )
            
            if not category_summary.empty:
                st.dataframe(category_summary, use_container_width=True)
            else:
                st.warning("No category data available.")
        
        with col2:
            st.subheader("Category Distribution")
            if not category_summary.empty:
                category_fig = create_category_comparison_chart(category_summary)
                st.plotly_chart(category_fig, use_container_width=True)
        
        # Category trends
        st.subheader("Category Trends Over Time")
        for category in processor.processed_data['vehicle_category'].unique():
            category_trend = processor.get_trend_data(
                category=category,
                start_date=start_date_str,
                end_date=end_date_str
            )
            
            if not category_trend.empty:
                trend_fig = create_trend_chart(
                    category_trend, 
                    f"{category} Registration Trends"
                )
                st.plotly_chart(trend_fig, use_container_width=True)
    
    with tab3:
        st.header("🏭 Manufacturer Analysis")
        
        # Manufacturer summary
        manufacturer_summary = processor.get_manufacturer_summary(
            category=category_filter,
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        if not manufacturer_summary.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Top Manufacturers")
                st.dataframe(manufacturer_summary.head(10), use_container_width=True)
            
            with col2:
                st.subheader("Manufacturer Performance")
                manufacturer_fig = create_manufacturer_chart(manufacturer_summary)
                st.plotly_chart(manufacturer_fig, use_container_width=True)
        else:
            st.warning("No manufacturer data available for the selected filters.")
        
        # Manufacturer trends
        if selected_manufacturer != 'All':
            st.subheader(f"📈 {selected_manufacturer} Trends")
            manufacturer_trend = processor.get_trend_data(
                manufacturer=selected_manufacturer,
                start_date=start_date_str,
                end_date=end_date_str
            )
            
            if not manufacturer_trend.empty:
                trend_fig = create_trend_chart(
                    manufacturer_trend,
                    f"{selected_manufacturer} Registration Trends"
                )
                st.plotly_chart(trend_fig, use_container_width=True)
    
    with tab4:
        st.header("📊 Growth Analysis")
        
        # Growth analysis
        growth_analysis = processor.get_growth_analysis(
            category=category_filter,
            manufacturer=manufacturer_filter,
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Year-over-Year (YoY) Growth")
            if not growth_analysis['yoy_growth'].empty:
                yoy_fig = create_growth_chart(
                    growth_analysis['yoy_growth'],
                    "YoY",
                    "Year-over-Year Growth Analysis"
                )
                st.plotly_chart(yoy_fig, use_container_width=True)
            else:
                st.warning("No YoY growth data available.")
        
        with col2:
            st.subheader("Quarter-over-Quarter (QoQ) Growth")
            if not growth_analysis['qoq_growth'].empty:
                qoq_fig = create_growth_chart(
                    growth_analysis['qoq_growth'],
                    "QoQ",
                    "Quarter-over-Quarter Growth Analysis"
                )
                st.plotly_chart(qoq_fig, use_container_width=True)
            else:
                st.warning("No QoQ growth data available.")
        
        # Growth metrics
        st.subheader("Growth Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if not growth_analysis['yoy_growth'].empty:
                latest_yoy = growth_analysis['yoy_growth']['yoy_growth'].iloc[-1]
                st.metric(
                    label="Latest YoY Growth",
                    value=f"{latest_yoy:.1f}%",
                    delta=None
                )
        
        with col2:
            if not growth_analysis['qoq_growth'].empty:
                latest_qoq = growth_analysis['qoq_growth']['qoq_growth'].iloc[-1]
                st.metric(
                    label="Latest QoQ Growth",
                    value=f"{latest_qoq:.1f}%",
                    delta=None
                )
        
        with col3:
            total_reg = growth_analysis['total_registrations']
            st.metric(
                label="Total Registrations",
                value=format_number(total_reg),
                delta=None
            )
    
    with tab5:
        st.header("🎯 Market Share Analysis")
        
        # Market share data
        market_share_data = processor.get_market_share_data(
            category=category_filter,
            start_date=start_date_str,
            end_date=end_date_str
        )
        
        if not market_share_data.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Market Share by Manufacturer")
                st.dataframe(market_share_data.head(10), use_container_width=True)
            
            with col2:
                st.subheader("Market Share Distribution")
                market_share_fig = create_market_share_chart(market_share_data)
                st.plotly_chart(market_share_fig, use_container_width=True)
        else:
            st.warning("No market share data available for the selected filters.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🚗 Vehicle Registration Dashboard | Built with Streamlit and Plotly</p>
        <p>Data Source: Vahan Dashboard (Sample Data for Demonstration)</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main() 