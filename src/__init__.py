"""
Vehicle Registration Dashboard - Source Package

This package contains the core modules for the vehicle registration dashboard.
"""

from .data_processor import VehicleDataProcessor
from .visualizations import (
    create_trend_chart,
    create_category_comparison_chart,
    create_manufacturer_chart,
    create_growth_chart,
    create_market_share_chart,
    create_heatmap_chart,
    create_dashboard_summary
)
from .utils import (
    calculate_growth_rate,
    calculate_yoy_growth,
    calculate_qoq_growth,
    format_number,
    get_color_for_growth,
    validate_date_range,
    get_vehicle_category_color,
    calculate_market_share
)

__version__ = "1.0.0"
__author__ = "Vehicle Registration Dashboard Team" 