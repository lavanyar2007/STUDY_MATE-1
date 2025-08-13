#!/usr/bin/env python3
"""
Restart StudyMate with Hugging Face
"""

import subprocess
import sys
import os
import time

def restart_studymate():
    """Restart StudyMate application."""
    
    print("🔄 Restarting StudyMate with Hugging Face...")
    
    try:
        # Kill any existing Streamlit processes (optional)
        print("🛑 Stopping any existing StudyMate instances...")
        
        # Launch new StudyMate instance
        print("🚀 Starting StudyMate with updated configuration...")
        
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "studymate_huggingface.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
        
    except KeyboardInterrupt:
        print("\n👋 StudyMate stopped by user")
    except Exception as e:
        print(f"❌ Error restarting StudyMate: {e}")
        print("Try manually: streamlit run studymate_huggingface.py")

if __name__ == "__main__":
    restart_studymate()
