#!/usr/bin/env python3
"""
StudyMate Application Launcher

Simple launcher script for the StudyMate application.
Handles environment setup and launches the Streamlit interface.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

def check_environment():
    """Check if the environment is properly configured."""
    print("🔍 Checking environment...")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  .env file not found. Please copy .env.example to .env and configure your settings.")
        print("   cp .env.example .env")
        return False
    
    # Check for required environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['IBM_WATSONX_API_KEY', 'IBM_WATSONX_PROJECT_ID']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("   Please configure these in your .env file.")
        return False
    
    print("✅ Environment configuration looks good!")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    print("📦 Checking dependencies...")
    
    try:
        import streamlit
        import sentence_transformers
        import faiss
        import fitz  # PyMuPDF
        print("✅ Core dependencies are installed!")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("   Please install dependencies with: pip install -r requirements.txt")
        return False

def create_directories():
    """Create necessary directories."""
    print("📁 Creating directories...")
    
    directories = ['data', 'uploads']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ Directories created!")

def launch_app():
    """Launch the Streamlit application."""
    print("🚀 Launching StudyMate...")
    print("   Opening browser at http://localhost:8501")
    print("   Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.headless", "false",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 StudyMate stopped. Goodbye!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error launching application: {e}")
        sys.exit(1)

def main():
    """Main launcher function."""
    print("=" * 50)
    print("📚 StudyMate - AI Academic Assistant")
    print("=" * 50)
    
    # Check environment and dependencies
    if not check_environment():
        sys.exit(1)
    
    if not check_dependencies():
        sys.exit(1)
    
    # Create necessary directories
    create_directories()
    
    # Launch the application
    launch_app()

if __name__ == "__main__":
    main()
