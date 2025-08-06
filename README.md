# Vehicle Registration Dashboard

An interactive dashboard focused on vehicle registration data from the Vahan Dashboard, designed with investors' perspective in mind.

## Features

- **Year-over-Year (YoY) and Quarter-over-Quarter (QoQ) Growth Analysis**
  - Total vehicles by category (2W/3W/4W)
  - Manufacturer-wise registration data
- **Interactive Dashboard**
  - Date range selection
  - Filters by vehicle category/manufacturer
  - Trend graphs with percentage change indicators
- **Investor-Friendly Insights**
  - Growth trends visualization
  - Market share analysis
  - Performance comparisons

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd vehicle-registration-dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the dashboard:
```bash
streamlit run app.py
```

4. Open your browser and navigate to `http://localhost:8501`

## Project Structure

```
vehicle-registration-dashboard/
├── app.py                 # Main Streamlit application
├── data/
│   ├── raw/              # Raw data files
│   └── processed/        # Processed data files
├── src/
│   ├── data_processor.py # Data processing utilities
│   ├── visualizations.py # Chart and graph functions
│   └── utils.py         # Helper functions
├── requirements.txt      # Python dependencies
├── README.md           # Project documentation
└── .gitignore          # Git ignore file
```

## Data Assumptions

- Data is sourced from Vahan Dashboard public data
- Vehicle categories: 2W (Two-Wheeler), 3W (Three-Wheeler), 4W (Four-Wheeler)
- Manufacturer data includes major automotive brands
- Growth calculations are based on registration volumes
- Data is updated periodically (monthly/quarterly)

## Key Insights

### Growth Trends
- **2W Segment**: Dominates the market with highest registration volumes
- **4W Segment**: Shows steady growth with premium market focus
- **3W Segment**: Emerging market with potential for growth

### Manufacturer Performance
- Market leaders in each category
- Emerging players and their growth trajectories
- Seasonal patterns in registrations

## Feature Roadmap

### Phase 1 (Current)
- [x] Basic dashboard with YoY/QoQ growth
- [x] Vehicle category filters
- [x] Manufacturer analysis
- [x] Trend visualizations

### Phase 2 (Future)
- [ ] Real-time data integration
- [ ] Advanced analytics (predictive modeling)
- [ ] Export functionality
- [ ] Mobile-responsive design
- [ ] API endpoints for data access

### Phase 3 (Advanced)
- [ ] Machine learning insights
- [ ] Automated reporting
- [ ] Multi-region analysis
- [ ] Investment recommendations

## Technical Details

### Data Processing
- Python pandas for data manipulation
- SQL-like operations for data aggregation
- Automated data cleaning and validation

### Visualization
- Streamlit for interactive dashboard
- Plotly for interactive charts
- Responsive design for better UX

### Code Quality
- Modular code structure
- Comprehensive documentation
- Version control with Git
- Clean, readable code

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or support, please open an issue on GitHub. 

## Real-Time Data Collection

This dashboard fetches real-time vehicle registration data from the official Vahan Dashboard (https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml) using Selenium. The scraper loads the dashboard page, extracts the vehicle type-wise and manufacturer-wise tables, and integrates them into the dashboard. If scraping fails, the dashboard falls back to sample data.

### Requirements for Real-Time Scraping
- Google Chrome browser (latest recommended)
- ChromeDriver (automatically managed by `webdriver-manager`)
- Python packages: `selenium`, `webdriver-manager`

### How It Works
- On dashboard startup, the app attempts to fetch the latest data from the Vahan Dashboard.
- If successful, the dashboard displays the real-time data.
- If scraping fails (e.g., site structure changes, network issues), the dashboard uses sample data for demonstration.

### Notes
- The scraping process is read-only and does not interact with any protected or personal data.
- The Vahan Dashboard may change its structure or add anti-bot measures, which could break scraping. In such cases, update the scraper logic as needed. 