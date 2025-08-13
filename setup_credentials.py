#!/usr/bin/env python3
"""
Interactive setup for IBM Granite AI credentials
"""

import os

def setup_credentials():
    """Interactive setup for IBM credentials."""
    
    print("🚀 StudyMate - IBM Granite AI Setup")
    print("=" * 50)
    
    print("\n📋 You need two things from IBM Cloud:")
    print("1. API Key from: https://cloud.ibm.com/iam/apikeys")
    print("2. Project ID from: https://dataplatform.cloud.ibm.com/projects")
    
    print("\n🆓 Don't have IBM Cloud account? Get it free:")
    print("   https://cloud.ibm.com/registration")
    
    choice = input("\nDo you have your IBM credentials ready? (y/n): ").lower().strip()
    
    if choice == 'y':
        print("\n🔑 Enter your IBM credentials:")
        api_key = input("IBM API Key: ").strip()
        project_id = input("IBM Project ID: ").strip()
        
        if api_key and project_id:
            # Update .env file
            env_content = f"""# IBM Watsonx AI Configuration
# Your actual IBM Cloud credentials

IBM_WATSONX_API_KEY={api_key}
IBM_WATSONX_PROJECT_ID={project_id}
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com

# Credentials configured on: {os.popen('date /t').read().strip()}
"""
            
            with open('.env', 'w') as f:
                f.write(env_content)
            
            print("\n✅ Credentials saved to .env file!")
            print("🔄 Please restart StudyMate to activate IBM Granite AI")
            
            # Test the credentials
            test_choice = input("\nTest credentials now? (y/n): ").lower().strip()
            if test_choice == 'y':
                os.system('python test_credentials.py')
        else:
            print("❌ Invalid credentials. Please try again.")
    
    else:
        print("\n📖 Step-by-step guide:")
        print("1. Go to https://cloud.ibm.com/registration")
        print("2. Sign up for free IBM Cloud account")
        print("3. Create Watsonx AI service")
        print("4. Get API Key from IAM settings")
        print("5. Get Project ID from Watsonx projects")
        print("6. Run this script again with your credentials")
        
        print("\n💡 For detailed instructions, check the .env file!")

if __name__ == "__main__":
    setup_credentials()
