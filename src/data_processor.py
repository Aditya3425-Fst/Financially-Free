"""
Data processing module for vehicle registration dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import json
from typing import Dict, List, Optional, Tuple
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Import utils functions
try:
    from .utils import calculate_yoy_growth, calculate_qoq_growth, calculate_market_share
except ImportError:
    from utils import calculate_yoy_growth, calculate_qoq_growth, calculate_market_share


class VehicleDataProcessor:
    """
    Class to handle vehicle registration data processing.
    """
    
    def __init__(self):
        self.data = None
        self.processed_data = None
        
    def generate_sample_data(self) -> pd.DataFrame:
        """
        Generate sample vehicle registration data for demonstration.
        This simulates data that would come from Vahan Dashboard.
        
        Returns:
            DataFrame with sample vehicle registration data
        """
        # Generate date range for the last 3 years
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3*365)
        date_range = pd.date_range(start=start_date, end=end_date, freq='M')
        
        # Sample manufacturers for each category
        manufacturers_2w = ['Hero MotoCorp', 'Honda', 'Bajaj', 'TVS', 'Yamaha', 'Royal Enfield']
        manufacturers_3w = ['Bajaj Auto', 'TVS Motor', 'Mahindra', 'Piaggio', 'Atul Auto']
        manufacturers_4w = ['Maruti Suzuki', 'Hyundai', 'Tata Motors', 'Mahindra', 'Honda', 'Toyota', 'Kia']
        
        data = []
        
        for date in date_range:
            # Generate data for each vehicle category
            for category in ['2W', '3W', '4W']:
                if category == '2W':
                    manufacturers = manufacturers_2w
                    base_volume = 50000
                elif category == '3W':
                    manufacturers = manufacturers_3w
                    base_volume = 5000
                else:  # 4W
                    manufacturers = manufacturers_4w
                    base_volume = 20000
                
                for manufacturer in manufacturers:
                    # Add some seasonality and trend
                    seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * date.month / 12)
                    trend_factor = 1 + 0.02 * (date.year - start_date.year)
                    
                    # Add some randomness
                    random_factor = np.random.uniform(0.8, 1.2)
                    
                    # Calculate registration volume
                    volume = int(base_volume * seasonal_factor * trend_factor * random_factor)
                    
                    data.append({
                        'date': date,
                        'vehicle_category': category,
                        'manufacturer': manufacturer,
                        'registrations': volume,
                        'year': date.year,
                        'month': date.month,
                        'quarter': date.quarter
                    })
        
        return pd.DataFrame(data)
    
    def fetch_realtime_data(self) -> pd.DataFrame:
        """
        Scrape real-time vehicle registration data from Vahan Dashboard.
        Returns:
            DataFrame with vehicle registration data
        """
        url = "https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml"
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        driver = None
        try:
            driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
            driver.get(url)
            wait = WebDriverWait(driver, 20)
            # Wait for the main table to load (vehicle type-wise)
            wait.until(EC.presence_of_element_located((By.XPATH, '//table[contains(@class, "table")]')))
            time.sleep(2)  # Let JS finish rendering
            tables = driver.find_elements(By.XPATH, '//table[contains(@class, "table")]')
            dfs = []
            for table in tables:
                html = table.get_attribute('outerHTML')
                df_list = pd.read_html(html)
                if df_list:
                    dfs.append(df_list[0])
            driver.quit()
            # Heuristic: first table is vehicle type-wise, second is manufacturer-wise
            if len(dfs) < 2:
                raise ValueError("Could not find both required tables.")
            # Vehicle type-wise
            type_df = dfs[0]
            # Manufacturer-wise
            manu_df = dfs[1]
            # Standardize columns and merge for unified processing
            # Example: type_df columns: ['Vehicle Category', 'Registrations']
            # manu_df columns: ['Manufacturer', 'Registrations']
            # Add category column to manu_df for compatibility
            manu_df['vehicle_category'] = '4W'  # Heuristic, update as needed
            type_df = type_df.rename(columns={type_df.columns[0]: 'vehicle_category', type_df.columns[1]: 'registrations'})
            manu_df = manu_df.rename(columns={manu_df.columns[0]: 'manufacturer', manu_df.columns[1]: 'registrations'})
            # Add date column as today
            today = pd.Timestamp.today().normalize()
            type_df['date'] = today
            manu_df['date'] = today
            # Add manufacturer column to type_df for compatibility
            type_df['manufacturer'] = None
            # Add vehicle_category to manu_df if not present
            if 'vehicle_category' not in manu_df.columns:
                manu_df['vehicle_category'] = None
            # Combine
            combined = pd.concat([type_df, manu_df], ignore_index=True, sort=False)
            # Fill missing columns
            for col in ['vehicle_category', 'manufacturer', 'registrations', 'date']:
                if col not in combined.columns:
                    combined[col] = None
            # Clean up
            combined['registrations'] = pd.to_numeric(combined['registrations'], errors='coerce').fillna(0).astype(int)
            combined['date'] = pd.to_datetime(combined['date'])
            return combined[['date', 'vehicle_category', 'manufacturer', 'registrations']]
        except Exception as e:
            if driver:
                driver.quit()
            print(f"[ERROR] Real-time scraping failed: {e}")
            return None

    def load_data(self, file_path: Optional[str] = None, use_realtime: bool = True) -> pd.DataFrame:
        """
        Load vehicle registration data.
        Args:
            file_path: Path to data file (if None, generates sample or real-time data)
            use_realtime: If True, try to fetch real-time data first
        Returns:
            DataFrame with vehicle registration data
        """
        if use_realtime:
            realtime_df = self.fetch_realtime_data()
            if realtime_df is not None and not realtime_df.empty:
                self.data = realtime_df
            else:
                print("[INFO] Falling back to sample data.")
                self.data = self.generate_sample_data()
        elif file_path and os.path.exists(file_path):
            self.data = pd.read_csv(file_path)
        else:
            self.data = self.generate_sample_data()
        # Ensure date column is datetime
        if 'date' in self.data.columns:
            self.data['date'] = pd.to_datetime(self.data['date'])
        return self.data
    
    def process_data(self) -> pd.DataFrame:
        """
        Process the loaded data for analysis.
        
        Returns:
            Processed DataFrame
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        self.processed_data = self.data.copy()
        
        # Add additional calculated columns
        self.processed_data['year'] = self.processed_data['date'].dt.year
        self.processed_data['month'] = self.processed_data['date'].dt.month
        self.processed_data['quarter'] = self.processed_data['date'].dt.quarter
        
        return self.processed_data
    
    def get_category_summary(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get summary statistics by vehicle category.
        
        Args:
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            DataFrame with category summary
        """
        if self.processed_data is None:
            self.process_data()
        
        data = self.processed_data.copy()
        
        # Apply date filters if provided
        if start_date:
            data = data[data['date'] >= pd.to_datetime(start_date)]
        if end_date:
            data = data[data['date'] <= pd.to_datetime(end_date)]
        
        # Group by category and calculate summary
        summary = data.groupby('vehicle_category').agg({
            'registrations': ['sum', 'mean', 'count']
        }).reset_index()
        
        summary.columns = ['vehicle_category', 'total_registrations', 'avg_registrations', 'data_points']
        
        return summary
    
    def get_manufacturer_summary(self, category: Optional[str] = None, 
                               start_date: Optional[str] = None, 
                               end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get summary statistics by manufacturer.
        
        Args:
            category: Vehicle category filter (optional)
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            DataFrame with manufacturer summary
        """
        if self.processed_data is None:
            self.process_data()
        
        data = self.processed_data.copy()
        
        # Apply filters
        if category:
            data = data[data['vehicle_category'] == category]
        if start_date:
            data = data[data['date'] >= pd.to_datetime(start_date)]
        if end_date:
            data = data[data['date'] <= pd.to_datetime(end_date)]
        
        # Group by manufacturer and calculate summary
        summary = data.groupby(['vehicle_category', 'manufacturer']).agg({
            'registrations': ['sum', 'mean', 'count']
        }).reset_index()
        
        summary.columns = ['vehicle_category', 'manufacturer', 'total_registrations', 'avg_registrations', 'data_points']
        
        return summary.sort_values('total_registrations', ascending=False)
    
    def get_growth_analysis(self, category: Optional[str] = None,
                           manufacturer: Optional[str] = None,
                           start_date: Optional[str] = None,
                           end_date: Optional[str] = None) -> Dict:
        """
        Get YoY and QoQ growth analysis.
        
        Args:
            category: Vehicle category filter (optional)
            manufacturer: Manufacturer filter (optional)
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            Dictionary with growth analysis
        """
        if self.processed_data is None:
            self.process_data()
        
        data = self.processed_data.copy()
        
        # Apply filters
        if category:
            data = data[data['vehicle_category'] == category]
        if manufacturer:
            data = data[data['manufacturer'] == manufacturer]
        if start_date:
            data = data[data['date'] >= pd.to_datetime(start_date)]
        if end_date:
            data = data[data['date'] <= pd.to_datetime(end_date)]
        
        # Calculate YoY growth
        yoy_data = calculate_yoy_growth(data, 'date', 'registrations')
        
        # Calculate QoQ growth
        qoq_data = calculate_qoq_growth(data, 'date', 'registrations')
        
        return {
            'yoy_growth': yoy_data,
            'qoq_growth': qoq_data,
            'total_registrations': data['registrations'].sum(),
            'avg_registrations': data['registrations'].mean()
        }
    
    def get_trend_data(self, category: Optional[str] = None,
                      manufacturer: Optional[str] = None,
                      start_date: Optional[str] = None,
                      end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get trend data for visualization.
        
        Args:
            category: Vehicle category filter (optional)
            manufacturer: Manufacturer filter (optional)
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            DataFrame with trend data
        """
        if self.processed_data is None:
            self.process_data()
        
        data = self.processed_data.copy()
        
        # Apply filters
        if category:
            data = data[data['vehicle_category'] == category]
        if manufacturer:
            data = data[data['manufacturer'] == manufacturer]
        if start_date:
            data = data[data['date'] >= pd.to_datetime(start_date)]
        if end_date:
            data = data[data['date'] <= pd.to_datetime(end_date)]
        
        # Group by date and sum registrations
        trend_data = data.groupby('date')['registrations'].sum().reset_index()
        trend_data = trend_data.sort_values('date')
        
        return trend_data
    
    def get_market_share_data(self, category: Optional[str] = None,
                            start_date: Optional[str] = None,
                            end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Get market share data for manufacturers.
        
        Args:
            category: Vehicle category filter (optional)
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            DataFrame with market share data
        """
        if self.processed_data is None:
            self.process_data()
        
        data = self.processed_data.copy()
        
        # Apply filters
        if category:
            data = data[data['vehicle_category'] == category]
        if start_date:
            data = data[data['date'] >= pd.to_datetime(start_date)]
        if end_date:
            data = data[data['date'] <= pd.to_datetime(end_date)]
        
        # Calculate market share
        market_share = calculate_market_share(data, 'manufacturer', 'registrations')
        
        return market_share 