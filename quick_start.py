#!/usr/bin/env python3
"""
Quick Start Script for Fake News Detector
This script helps you get the app running quickly
"""

import os
import sys
import subprocess
import platform

def print_banner():
    """Print welcome banner"""
    print("🔍" * 50)
    print("🔍           FAKE NEWS DETECTOR - QUICK START           🔍")
    print("🔍" * 50)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("   This app requires Python 3.8 or higher")
        print("   Please upgrade Python and try again")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True

def check_pip():
    """Check if pip is available"""
    print("\n📦 Checking pip availability...")
    
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ pip not found")
        print("   Please install pip and try again")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("\n📥 Installing dependencies...")
    
    try:
        # Install requirements
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("   Please check your internet connection and try again")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ["data", "fake_news_model", ".streamlit"]
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
        else:
            print(f"✅ Directory exists: {directory}")
    
    return True

def create_sample_secrets():
    """Create sample secrets file"""
    print("\n🔐 Creating sample secrets file...")
    
    secrets_file = ".streamlit/secrets.toml"
    
    if not os.path.exists(secrets_file):
        sample_secrets = '''# Sample secrets file for Fake News Detector
# Get a free API key from https://newsapi.org/
NEWS_API_KEY = "your_api_key_here"

# Add other API keys as needed
# TRANSLATION_API_KEY = "your_key_here"
'''
        
        with open(secrets_file, 'w') as f:
            f.write(sample_secrets)
        
        print("✅ Created sample secrets file")
        print("   Edit .streamlit/secrets.toml to add your API keys")
    else:
        print("✅ Secrets file already exists")
    
    return True

def run_tests():
    """Run component tests"""
    print("\n🧪 Running component tests...")
    
    try:
        result = subprocess.run([sys.executable, "test_app.py"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("⚠️ Some tests failed. Check the output above.")
            return False
            
    except FileNotFoundError:
        print("⚠️ Test script not found. Skipping tests.")
        return True

def start_app():
    """Start the Streamlit app"""
    print("\n🚀 Starting Fake News Detector...")
    print("\n📋 Quick Start Guide:")
    print("1. The app will open in your default browser")
    print("2. Use these demo accounts to login:")
    print("   - Username: admin | Password: admin123")
    print("   - Username: demo | Password: demo123")
    print("3. Start analyzing articles!")
    print("\n" + "="*50)
    
    try:
        # Start Streamlit
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        print("\n\n👋 App stopped by user")
    except Exception as e:
        print(f"\n❌ Failed to start app: {e}")

def main():
    """Main quick start function"""
    print_banner()
    
    # Check prerequisites
    if not check_python_version():
        return
    
    if not check_pip():
        return
    
    # Setup
    if not create_directories():
        return
    
    if not create_sample_secrets():
        return
    
    # Install dependencies
    if not install_dependencies():
        return
    
    # Run tests
    if not run_tests():
        print("⚠️ Tests failed, but you can still try to run the app")
    
    # Ask user if they want to start the app
    print("\n" + "="*50)
    response = input("🎯 Ready to start the app? (y/n): ").lower().strip()
    
    if response in ['y', 'yes', '']:
        start_app()
    else:
        print("\n📚 Manual start instructions:")
        print("1. Open terminal/command prompt")
        print("2. Navigate to this directory")
        print("3. Run: streamlit run app.py")
        print("4. Open browser to: http://localhost:8501")
        print("\n🔑 Demo accounts:")
        print("   - Username: admin | Password: admin123")
        print("   - Username: demo | Password: demo123")

if __name__ == "__main__":
    main()
