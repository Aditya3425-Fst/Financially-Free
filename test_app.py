#!/usr/bin/env python3
"""
Test script for Vehicle Registration Dashboard
"""

import sys
import os
import pandas as pd
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_data_processor():
    """Test the data processor functionality."""
    print("Testing Data Processor...")
    
    try:
        from data_processor import VehicleDataProcessor
        
        # Initialize processor
        processor = VehicleDataProcessor()
        
        # Generate sample data
        data = processor.generate_sample_data()
        print(f"✅ Generated {len(data)} sample records")
        
        # Process data
        processor.load_data()
        processed_data = processor.process_data()
        print(f"✅ Processed {len(processed_data)} records")
        
        # Test category summary
        category_summary = processor.get_category_summary()
        print(f"✅ Category summary generated with {len(category_summary)} categories")
        
        # Test manufacturer summary
        manufacturer_summary = processor.get_manufacturer_summary()
        print(f"✅ Manufacturer summary generated with {len(manufacturer_summary)} manufacturers")
        
        # Test growth analysis
        growth_analysis = processor.get_growth_analysis()
        print(f"✅ Growth analysis completed")
        
        # Test trend data
        trend_data = processor.get_trend_data()
        print(f"✅ Trend data generated with {len(trend_data)} data points")
        
        # Test market share data
        market_share_data = processor.get_market_share_data()
        print(f"✅ Market share data generated with {len(market_share_data)} manufacturers")
        
        return True
        
    except Exception as e:
        print(f"❌ Data processor test failed: {e}")
        return False

def test_visualizations():
    """Test the visualization functionality."""
    print("\nTesting Visualizations...")
    
    try:
        from visualizations import (
            create_trend_chart,
            create_category_comparison_chart,
            create_manufacturer_chart,
            create_growth_chart,
            create_market_share_chart
        )
        
        # Create sample data for testing
        dates = pd.date_range(start='2021-01-01', end='2023-12-31', freq='M')
        trend_data = pd.DataFrame({
            'date': dates,
            'registrations': [1000 + i * 100 for i in range(len(dates))]
        })
        
        # Test trend chart
        trend_fig = create_trend_chart(trend_data)
        print("✅ Trend chart created successfully")
        
        # Test category comparison chart
        category_data = pd.DataFrame({
            'vehicle_category': ['2W', '3W', '4W'],
            'total_registrations': [500000, 50000, 200000]
        })
        category_fig = create_category_comparison_chart(category_data)
        print("✅ Category comparison chart created successfully")
        
        # Test manufacturer chart
        manufacturer_data = pd.DataFrame({
            'manufacturer': ['Hero', 'Honda', 'Bajaj', 'TVS'],
            'total_registrations': [100000, 80000, 60000, 40000]
        })
        manufacturer_fig = create_manufacturer_chart(manufacturer_data)
        print("✅ Manufacturer chart created successfully")
        
        # Test market share chart
        market_share_data = pd.DataFrame({
            'manufacturer': ['Hero', 'Honda', 'Bajaj', 'TVS'],
            'market_share': [35, 25, 20, 20]
        })
        market_share_fig = create_market_share_chart(market_share_data)
        print("✅ Market share chart created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Visualization test failed: {e}")
        return False

def test_utils():
    """Test the utility functions."""
    print("\nTesting Utils...")
    
    try:
        from utils import (
            calculate_growth_rate,
            format_number,
            get_color_for_growth,
            get_vehicle_category_color
        )
        
        # Test growth rate calculation
        growth_rate = calculate_growth_rate(120, 100)
        assert growth_rate == 20.0, f"Expected 20.0, got {growth_rate}"
        print("✅ Growth rate calculation works")
        
        # Test number formatting
        formatted = format_number(1500000)
        assert formatted == "1.5M", f"Expected 1.5M, got {formatted}"
        print("✅ Number formatting works")
        
        # Test color functions
        color = get_color_for_growth(10)
        assert color == '#00FF00', f"Expected #00FF00, got {color}"
        print("✅ Color functions work")
        
        category_color = get_vehicle_category_color('2W')
        assert category_color == '#1f77b4', f"Expected #1f77b4, got {category_color}"
        print("✅ Category color function works")
        
        return True
        
    except Exception as e:
        print(f"❌ Utils test failed: {e}")
        return False

def main():
    """Main test function."""
    print("🚗 Vehicle Registration Dashboard - Test Suite")
    print("=" * 50)
    
    # Run tests
    tests = [
        test_data_processor,
        test_visualizations,
        test_utils
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The dashboard is ready to use.")
        print("\nTo run the dashboard:")
        print("1. Run: streamlit run app.py")
        print("2. Open your browser to: http://localhost:8501")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 