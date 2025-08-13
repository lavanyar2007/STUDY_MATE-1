#!/usr/bin/env python3
"""
Setup script for StudyMate with Hugging Face integration
"""

import os
import subprocess
import sys

def install_requirements():
    """Install required packages."""
    print("🚀 Installing Hugging Face dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements_huggingface.txt"
        ])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_huggingface_token():
    """Interactive setup for Hugging Face token."""
    
    print("\n🤗 Hugging Face Token Setup")
    print("=" * 40)
    
    print("\n📋 To get full AI power, you need a free Hugging Face token:")
    print("1. Go to: https://huggingface.co/join (FREE signup)")
    print("2. Get token: https://huggingface.co/settings/tokens")
    print("3. Create a 'Read' token (free)")
    
    choice = input("\nDo you have a Hugging Face token? (y/n): ").lower().strip()
    
    if choice == 'y':
        token = input("Enter your Hugging Face token: ").strip()
        
        if token:
            # Update .env file
            env_content = f"""# Hugging Face Configuration
# Your free Hugging Face token for enhanced AI models

HUGGINGFACE_API_TOKEN={token}

# Model Configuration (Free models from Hugging Face)
LLM_MODEL=microsoft/DialoGPT-medium
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Alternative models you can try:
# LLM_MODEL=microsoft/DialoGPT-large
# LLM_MODEL=facebook/blenderbot-400M-distill
# LLM_MODEL=google/flan-t5-base

# Token configured on: {os.popen('date /t').read().strip() if os.name == 'nt' else os.popen('date').read().strip()}
"""
            
            with open('.env', 'w') as f:
                f.write(env_content)
            
            print("✅ Hugging Face token saved to .env file!")
            return True
        else:
            print("❌ Invalid token. Please try again.")
            return False
    
    else:
        print("\n📖 No problem! StudyMate works without a token too:")
        print("• You'll get demo responses")
        print("• Basic functionality works")
        print("• Get a token later for full AI power")
        
        # Create basic .env without token
        env_content = """# Hugging Face Configuration
# Get your free token from: https://huggingface.co/settings/tokens

HUGGINGFACE_API_TOKEN=your_huggingface_token_here

# Model Configuration (Free models)
LLM_MODEL=microsoft/DialoGPT-medium
EMBEDDING_MODEL=all-MiniLM-L6-v2

# To enable full AI:
# 1. Sign up at: https://huggingface.co/join
# 2. Get token: https://huggingface.co/settings/tokens
# 3. Replace 'your_huggingface_token_here' with your token
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("✅ Basic configuration saved!")
        return True

def test_setup():
    """Test the Hugging Face setup."""
    print("\n🧪 Testing Hugging Face setup...")
    
    try:
        from transformers import pipeline
        from sentence_transformers import SentenceTransformer
        import torch
        
        print("✅ Transformers library working")
        print("✅ Sentence Transformers working")
        print(f"✅ PyTorch working (CUDA available: {torch.cuda.is_available()})")
        
        # Test basic model loading
        print("🔄 Testing model loading...")
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Embedding model loaded successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Setup test failed: {e}")
        return False

def main():
    """Main setup process."""
    print("🤗 StudyMate - Hugging Face Setup")
    print("=" * 50)
    
    # Step 1: Install dependencies
    if not install_requirements():
        print("❌ Setup failed at dependency installation")
        return
    
    # Step 2: Setup Hugging Face token
    if not setup_huggingface_token():
        print("❌ Setup failed at token configuration")
        return
    
    # Step 3: Test setup
    if not test_setup():
        print("⚠️ Setup completed but tests failed")
        print("You can still try running StudyMate")
    else:
        print("✅ Setup completed successfully!")
    
    print("\n🚀 Ready to launch StudyMate!")
    print("Run: streamlit run studymate_huggingface.py")
    
    # Ask if user wants to launch now
    launch = input("\nLaunch StudyMate now? (y/n): ").lower().strip()
    if launch == 'y':
        try:
            subprocess.run([sys.executable, "-m", "streamlit", "run", "studymate_huggingface.py"])
        except KeyboardInterrupt:
            print("\n👋 StudyMate closed. Thanks for using it!")
        except Exception as e:
            print(f"❌ Failed to launch: {e}")
            print("Try manually: streamlit run studymate_huggingface.py")

if __name__ == "__main__":
    main()
