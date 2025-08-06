#!/usr/bin/env python3
"""
Setup script for Vehicle Registration Dashboard
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages."""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False
    return True

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    try:
        import streamlit
        import pandas
        import plotly
        import numpy
        print("✅ All required packages imported successfully!")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def run_dashboard():
    """Run the dashboard."""
    print("Starting the dashboard...")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8501"])
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user.")
    except Exception as e:
        print(f"❌ Error running dashboard: {e}")

def main():
    """Main setup function."""
    print("🚗 Vehicle Registration Dashboard Setup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("app.py"):
        print("❌ Please run this script from the project root directory.")
        return
    
    # Install requirements
    if not install_requirements():
        return
    
    # Test imports
    if not test_imports():
        return
    
    print("\n🎉 Setup completed successfully!")
    print("\nTo run the dashboard:")
    print("1. Run: streamlit run app.py")
    print("2. Open your browser to: http://localhost:8501")
    print("\nOr run this script with: python setup.py --run")
    
    # Check if user wants to run the dashboard
    if len(sys.argv) > 1 and sys.argv[1] == "--run":
        run_dashboard()

if __name__ == "__main__":
    main() 