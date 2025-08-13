#!/usr/bin/env python3
"""
Test IBM Granite AI credentials and connection
"""

import os
from dotenv import load_dotenv

def test_credentials():
    """Test if IBM credentials are properly configured."""
    
    # Load environment variables
    load_dotenv()
    
    # Get credentials
    api_key = os.getenv('IBM_WATSONX_API_KEY')
    project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
    url = os.getenv('IBM_WATSONX_URL')
    
    print("🔍 Testing IBM Granite AI Credentials...")
    print(f"API Key: {'✅ Set' if api_key and api_key != 'your_ibm_cloud_api_key_here' else '❌ Not set or placeholder'}")
    print(f"Project ID: {'✅ Set' if project_id and project_id != 'your_watsonx_project_id_here' else '❌ Not set or placeholder'}")
    print(f"URL: {'✅ Set' if url else '❌ Not set'}")
    
    if api_key and project_id and api_key != 'your_ibm_cloud_api_key_here':
        print("\n🚀 Attempting to connect to IBM Granite AI...")
        try:
            from ibm_watsonx_ai.foundation_models import ModelInference
            from ibm_watsonx_ai.credentials import Credentials
            
            credentials = Credentials(url=url, api_key=api_key)
            model = ModelInference(
                model_id="ibm/granite-13b-chat-v2",
                credentials=credentials,
                project_id=project_id
            )
            
            # Test with a simple prompt
            response = model.generate_text(
                prompt="Hello, this is a test. Please respond with 'IBM Granite AI is working!'",
                params={"max_new_tokens": 20}
            )
            
            print("✅ SUCCESS! IBM Granite AI is connected and working!")
            print(f"Test response: {response}")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            return False
    else:
        print("\n⚠️ Credentials not configured. Please update the .env file.")
        return False

if __name__ == "__main__":
    test_credentials()
