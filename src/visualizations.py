"""
Visualization module for vehicle registration dashboard.
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple

# Import utils functions
try:
    from .utils import get_vehicle_category_color, get_color_for_growth, format_number
except ImportError:
    from utils import get_vehicle_category_color, get_color_for_growth, format_number


def create_trend_chart(df: pd.DataFrame, title: str = "Registration Trends") -> go.Figure:
    """
    Create a trend chart showing registration volumes over time.
    
    Args:
        df: DataFrame with date and registrations columns
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['registrations'],
        mode='lines+markers',
        name='Registrations',
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=6)
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Registrations",
        hovermode='x unified',
        template='plotly_white',
        height=400
    )
    
    return fig


def create_category_comparison_chart(df: pd.DataFrame, title: str = "Vehicle Category Comparison") -> go.Figure:
    """
    Create a bar chart comparing vehicle categories.
    
    Args:
        df: DataFrame with vehicle_category and total_registrations columns
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    colors = [get_vehicle_category_color(cat) for cat in df['vehicle_category']]
    
    fig = go.Figure(data=[
        go.Bar(
            x=df['vehicle_category'],
            y=df['total_registrations'],
            marker_color=colors,
            text=[format_number(x) for x in df['total_registrations']],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title=title,
        xaxis_title="Vehicle Category",
        yaxis_title="Total Registrations",
        template='plotly_white',
        height=400
    )
    
    return fig


def create_manufacturer_chart(df: pd.DataFrame, title: str = "Manufacturer Performance") -> go.Figure:
    """
    Create a bar chart showing manufacturer performance.
    
    Args:
        df: DataFrame with manufacturer and total_registrations columns
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    # Limit to top 10 manufacturers for better visualization
    top_manufacturers = df.head(10)
    
    fig = go.Figure(data=[
        go.Bar(
            x=top_manufacturers['manufacturer'],
            y=top_manufacturers['total_registrations'],
            marker_color='#2ca02c',
            text=[format_number(x) for x in top_manufacturers['total_registrations']],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title=title,
        xaxis_title="Manufacturer",
        yaxis_title="Total Registrations",
        template='plotly_white',
        height=400,
        xaxis_tickangle=-45
    )
    
    return fig


def create_growth_chart(df: pd.DataFrame, growth_type: str = "YoY", title: str = None) -> go.Figure:
    """
    Create a growth chart showing YoY or QoQ growth.
    
    Args:
        df: DataFrame with growth data
        growth_type: Type of growth ("YoY" or "QoQ")
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    if title is None:
        title = f"{growth_type} Growth Analysis"
    
    # Determine the growth column
    growth_col = f"{growth_type.lower()}_growth"
    
    if growth_col not in df.columns:
        raise ValueError(f"Growth column '{growth_col}' not found in DataFrame")
    
    fig = go.Figure()
    
    # Add bars for growth rates
    colors = [get_color_for_growth(x) for x in df[growth_col]]
    
    fig.add_trace(go.Bar(
        x=df.index if 'date' not in df.columns else df['date'],
        y=df[growth_col],
        marker_color=colors,
        name=f'{growth_type} Growth',
        text=[f"{x:.1f}%" for x in df[growth_col]],
        textposition='auto'
    ))
    
    # Add zero line
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    
    fig.update_layout(
        title=title,
        xaxis_title="Period",
        yaxis_title=f"{growth_type} Growth (%)",
        template='plotly_white',
        height=400
    )
    
    return fig


def create_market_share_chart(df: pd.DataFrame, title: str = "Market Share Analysis") -> go.Figure:
    """
    Create a pie chart showing market share.
    
    Args:
        df: DataFrame with manufacturer and market_share columns
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    # Limit to top 10 manufacturers for better visualization
    top_manufacturers = df.head(10)
    
    fig = go.Figure(data=[
        go.Pie(
            labels=top_manufacturers['manufacturer'],
            values=top_manufacturers['market_share'],
            hole=0.3,
            textinfo='label+percent',
            textposition='inside'
        )
    ])
    
    fig.update_layout(
        title=title,
        template='plotly_white',
        height=400
    )
    
    return fig


def create_heatmap_chart(df: pd.DataFrame, title: str = "Registration Heatmap") -> go.Figure:
    """
    Create a heatmap showing registrations by month and year.
    
    Args:
        df: DataFrame with year, month, and registrations columns
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    # Pivot data for heatmap
    heatmap_data = df.pivot_table(
        values='registrations',
        index='year',
        columns='month',
        aggfunc='sum'
    ).fillna(0)
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale='Viridis',
        text=heatmap_data.values,
        texttemplate="%{text:,.0f}",
        textfont={"size": 10},
        colorbar=dict(title="Registrations")
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Month",
        yaxis_title="Year",
        template='plotly_white',
        height=400
    )
    
    return fig


def create_dashboard_summary(df: pd.DataFrame) -> go.Figure:
    """
    Create a summary dashboard with multiple metrics.
    
    Args:
        df: DataFrame with summary data
    
    Returns:
        Plotly figure object
    """
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('Total Registrations', 'Average Registrations', 'Data Points', 'Growth Rate'),
        specs=[[{"type": "indicator"}, {"type": "indicator"}],
               [{"type": "indicator"}, {"type": "indicator"}]]
    )
    
    # Total registrations
    total_reg = df['total_registrations'].sum() if 'total_registrations' in df.columns else 0
    fig.add_trace(go.Indicator(
        mode="number",
        value=total_reg,
        title={"text": "Total Registrations"},
        number={'valueformat': ',.0f'}
    ), row=1, col=1)
    
    # Average registrations
    avg_reg = df['avg_registrations'].mean() if 'avg_registrations' in df.columns else 0
    fig.add_trace(go.Indicator(
        mode="number",
        value=avg_reg,
        title={"text": "Average Registrations"},
        number={'valueformat': ',.0f'}
    ), row=1, col=2)
    
    # Data points
    data_points = df['data_points'].sum() if 'data_points' in df.columns else len(df)
    fig.add_trace(go.Indicator(
        mode="number",
        value=data_points,
        title={"text": "Data Points"},
        number={'valueformat': ',.0f'}
    ), row=2, col=1)
    
    # Growth rate (placeholder)
    growth_rate = 0  # This would be calculated from actual data
    fig.add_trace(go.Indicator(
        mode="number+delta",
        value=growth_rate,
        title={"text": "Growth Rate"},
        number={'valueformat': '.1f', 'suffix': '%'}
    ), row=2, col=2)
    
    fig.update_layout(
        title="Dashboard Summary",
        template='plotly_white',
        height=400
    )
    
    return fig


def create_comparison_chart(df1: pd.DataFrame, df2: pd.DataFrame, 
                          label1: str = "Current", label2: str = "Previous",
                          title: str = "Period Comparison") -> go.Figure:
    """
    Create a comparison chart between two periods.
    
    Args:
        df1: DataFrame for current period
        df2: DataFrame for previous period
        label1: Label for current period
        label2: Label for previous period
        title: Chart title
    
    Returns:
        Plotly figure object
    """
    fig = go.Figure()
    
    # Add traces for both periods
    if 'date' in df1.columns and 'registrations' in df1.columns:
        fig.add_trace(go.Scatter(
            x=df1['date'],
            y=df1['registrations'],
            mode='lines+markers',
            name=label1,
            line=dict(color='#1f77b4', width=2)
        ))
    
    if 'date' in df2.columns and 'registrations' in df2.columns:
        fig.add_trace(go.Scatter(
            x=df2['date'],
            y=df2['registrations'],
            mode='lines+markers',
            name=label2,
            line=dict(color='#ff7f0e', width=2)
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Registrations",
        hovermode='x unified',
        template='plotly_white',
        height=400
    )
    
    return fig 