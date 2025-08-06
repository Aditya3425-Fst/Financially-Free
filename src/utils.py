"""
Utility functions for the vehicle registration dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional


def calculate_growth_rate(current: float, previous: float) -> float:
    """
    Calculate growth rate percentage.
    
    Args:
        current: Current period value
        previous: Previous period value
    
    Returns:
        Growth rate as percentage
    """
    if previous == 0:
        return 0.0
    return ((current - previous) / previous) * 100


def calculate_yoy_growth(df: pd.DataFrame, date_col: str, value_col: str) -> pd.DataFrame:
    """
    Calculate Year-over-Year growth for given data.
    
    Args:
        df: DataFrame with date and value columns
        date_col: Name of the date column
        value_col: Name of the value column
    
    Returns:
        DataFrame with YoY growth calculations
    """
    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col])
    df_copy['year'] = df_copy[date_col].dt.year
    df_copy['month'] = df_copy[date_col].dt.month
    
    # Group by year and month, then calculate YoY
    yearly_data = df_copy.groupby(['year', 'month'])[value_col].sum().reset_index()
    
    # Calculate YoY growth
    yearly_data['yoy_growth'] = yearly_data.groupby('month')[value_col].pct_change() * 100
    
    return yearly_data


def calculate_qoq_growth(df: pd.DataFrame, date_col: str, value_col: str) -> pd.DataFrame:
    """
    Calculate Quarter-over-Quarter growth for given data.
    
    Args:
        df: DataFrame with date and value columns
        date_col: Name of the date column
        value_col: Name of the value column
    
    Returns:
        DataFrame with QoQ growth calculations
    """
    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col])
    df_copy['quarter'] = df_copy[date_col].dt.quarter
    df_copy['year'] = df_copy[date_col].dt.year
    
    # Group by year and quarter, then calculate QoQ
    quarterly_data = df_copy.groupby(['year', 'quarter'])[value_col].sum().reset_index()
    
    # Calculate QoQ growth
    quarterly_data['qoq_growth'] = quarterly_data.groupby('quarter')[value_col].pct_change() * 100
    
    return quarterly_data


def format_number(value: float) -> str:
    """
    Format large numbers for display.
    
    Args:
        value: Number to format
    
    Returns:
        Formatted string
    """
    if value >= 1e9:
        return f"{value/1e9:.1f}B"
    elif value >= 1e6:
        return f"{value/1e6:.1f}M"
    elif value >= 1e3:
        return f"{value/1e3:.1f}K"
    else:
        return f"{value:,.0f}"


def get_color_for_growth(growth_rate: float) -> str:
    """
    Get color based on growth rate.
    
    Args:
        growth_rate: Growth rate percentage
    
    Returns:
        Color string (green for positive, red for negative, gray for neutral)
    """
    if growth_rate > 0:
        return '#00FF00'  # Green
    elif growth_rate < 0:
        return '#FF0000'  # Red
    else:
        return '#808080'  # Gray


def validate_date_range(start_date: str, end_date: str) -> bool:
    """
    Validate date range.
    
    Args:
        start_date: Start date string
        end_date: End date string
    
    Returns:
        True if valid, False otherwise
    """
    try:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        return start <= end
    except:
        return False


def get_vehicle_category_color(category: str) -> str:
    """
    Get color for vehicle category.
    
    Args:
        category: Vehicle category (2W, 3W, 4W)
    
    Returns:
        Color string
    """
    colors = {
        '2W': '#1f77b4',  # Blue
        '3W': '#ff7f0e',  # Orange
        '4W': '#2ca02c'   # Green
    }
    return colors.get(category, '#808080')


def calculate_market_share(df: pd.DataFrame, group_col: str, value_col: str) -> pd.DataFrame:
    """
    Calculate market share for each group.
    
    Args:
        df: DataFrame with group and value columns
        group_col: Name of the group column
        value_col: Name of the value column
    
    Returns:
        DataFrame with market share calculations
    """
    total = df[value_col].sum()
    market_share = df.groupby(group_col)[value_col].sum().reset_index()
    market_share['market_share'] = (market_share[value_col] / total) * 100
    return market_share.sort_values('market_share', ascending=False) 