#!/usr/bin/env python3
"""
StudyMate Setup Script

Automated setup for StudyMate with IBM Granite integration.
This script will:
1. Install all required dependencies
2. Set up environment configuration
3. Verify IBM Watsonx connection
4. Launch the application
"""

import subprocess
import sys
import os
from pathlib import Path

def print_header():
    print("=" * 60)
    print("📚 StudyMate Setup - IBM Granite AI Integration")
    print("=" * 60)
    print()

def install_dependencies():
    """Install required Python packages."""
    print("📦 Installing dependencies...")
    
    packages = [
        "streamlit>=1.28.0",
        "PyMuPDF>=1.23.0", 
        "sentence-transformers>=2.2.2",
        "faiss-cpu>=1.7.4",
        "ibm-watsonx-ai>=1.0.0",
        "python-dotenv>=1.0.0",
        "numpy>=1.24.0"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--user"])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False
    
    print("✅ All dependencies installed successfully!")
    return True

def setup_environment():
    """Set up environment configuration."""
    print("\n🔧 Setting up environment...")
    
    env_content = """# IBM Watsonx AI Configuration
# Get these from your IBM Cloud account and Watsonx project
IBM_WATSONX_API_KEY=your_ibm_cloud_api_key_here
IBM_WATSONX_PROJECT_ID=your_watsonx_project_id_here
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com

# StudyMate Configuration
STUDYMATE_LOG_LEVEL=INFO
EMBEDDING_MODEL=all-MiniLM-L6-v2
LLM_MODEL=ibm/granite-13b-chat-v2
CHUNK_SIZE=500
OVERLAP_SIZE=100
TOP_K_CHUNKS=5
MAX_TOKENS=500
TEMPERATURE=0.3
"""
    
    # Create .env file if it doesn't exist
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env configuration file")
    else:
        print("ℹ️  .env file already exists")
    
    # Create data directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('uploads', exist_ok=True)
    print("✅ Created data directories")

def check_credentials():
    """Check if IBM Watsonx credentials are configured."""
    print("\n🔑 Checking IBM Watsonx credentials...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('IBM_WATSONX_API_KEY')
    project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
    
    if not api_key or api_key == 'your_ibm_cloud_api_key_here':
        print("⚠️  IBM Watsonx API key not configured")
        print("   Please edit .env file and add your IBM Cloud API key")
        return False
    
    if not project_id or project_id == 'your_watsonx_project_id_here':
        print("⚠️  IBM Watsonx Project ID not configured")
        print("   Please edit .env file and add your Watsonx project ID")
        return False
    
    print("✅ IBM Watsonx credentials configured")
    return True

def test_imports():
    """Test if all required packages can be imported."""
    print("\n🧪 Testing package imports...")
    
    packages = [
        ('streamlit', 'Streamlit web framework'),
        ('fitz', 'PyMuPDF for PDF processing'),
        ('sentence_transformers', 'SentenceTransformers for embeddings'),
        ('faiss', 'FAISS for vector search'),
        ('ibm_watsonx_ai', 'IBM Watsonx AI SDK'),
        ('dotenv', 'Python-dotenv for environment variables'),
        ('numpy', 'NumPy for numerical operations')
    ]
    
    all_good = True
    for package, description in packages:
        try:
            __import__(package)
            print(f"✅ {description}")
        except ImportError as e:
            print(f"❌ {description}: {e}")
            all_good = False
    
    return all_good

def launch_application():
    """Launch StudyMate application."""
    print("\n🚀 Launching StudyMate...")
    print("   Opening browser at http://localhost:8501")
    print("   Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "studymate_complete.py",
            "--server.headless", "false",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 StudyMate stopped. Goodbye!")
    except Exception as e:
        print(f"❌ Error launching application: {e}")

def show_instructions():
    """Show setup instructions."""
    print("\n📋 SETUP INSTRUCTIONS:")
    print()
    print("1. Get IBM Watsonx Credentials:")
    print("   • Go to https://cloud.ibm.com/")
    print("   • Create/access your IBM Cloud account")
    print("   • Create a Watsonx AI service instance")
    print("   • Get API key from: https://cloud.ibm.com/iam/apikeys")
    print("   • Get Project ID from your Watsonx project")
    print()
    print("2. Configure Credentials:")
    print("   • Edit the .env file created by this script")
    print("   • Replace 'your_ibm_cloud_api_key_here' with your actual API key")
    print("   • Replace 'your_watsonx_project_id_here' with your actual Project ID")
    print()
    print("3. Launch StudyMate:")
    print("   • Run this setup script again, or")
    print("   • Run: streamlit run studymate_complete.py")
    print()

def main():
    """Main setup function."""
    print_header()
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Dependency installation failed. Please check your Python environment.")
        return
    
    # Step 2: Setup environment
    setup_environment()
    
    # Step 3: Test imports
    if not test_imports():
        print("❌ Some packages failed to import. Please check the installation.")
        return
    
    # Step 4: Check credentials
    credentials_ok = check_credentials()
    
    if not credentials_ok:
        show_instructions()
        print("\n⚠️  Please configure your IBM Watsonx credentials before launching.")
        response = input("Do you want to launch anyway? (y/N): ").lower().strip()
        if response != 'y':
            print("Setup completed. Configure credentials and run again.")
            return
    
    # Step 5: Launch application
    print("\n🎉 Setup completed successfully!")
    print("StudyMate is ready with IBM Granite AI integration!")
    
    response = input("Launch StudyMate now? (Y/n): ").lower().strip()
    if response != 'n':
        launch_application()
    else:
        print("You can launch StudyMate later with: streamlit run studymate_complete.py")

if __name__ == "__main__":
    main()
