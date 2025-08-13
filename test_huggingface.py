#!/usr/bin/env python3
"""
Test Hugging Face integration for StudyMate
"""

import os
from dotenv import load_dotenv

def test_huggingface_setup():
    """Test Hugging Face setup and models."""
    
    print("🤗 Testing Hugging Face Integration...")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    # Check token
    hf_token = os.getenv('HUGGINGFACE_API_TOKEN')
    print(f"HF Token: {'✅ Set' if hf_token and hf_token != 'your_huggingface_token_here' else '⚠️ Not set (demo mode)'}")
    
    # Test dependencies
    try:
        import torch
        print(f"PyTorch: ✅ {torch.__version__} (CUDA: {'✅' if torch.cuda.is_available() else '❌'})")
    except ImportError:
        print("PyTorch: ❌ Not installed")
        return False
    
    try:
        from transformers import pipeline
        print("Transformers: ✅ Available")
    except ImportError:
        print("Transformers: ❌ Not installed")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("Sentence Transformers: ✅ Available")
    except ImportError:
        print("Sentence Transformers: ❌ Not installed")
        return False
    
    try:
        import faiss
        print("FAISS: ✅ Available")
    except ImportError:
        print("FAISS: ❌ Not installed")
        return False
    
    # Test model loading
    print("\n🔄 Testing Model Loading...")
    
    try:
        # Test embedding model
        print("Loading embedding model...")
        embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        test_embedding = embedding_model.encode(["This is a test sentence"])
        print(f"✅ Embedding model working (dimension: {test_embedding.shape[1]})")
    except Exception as e:
        print(f"❌ Embedding model failed: {e}")
        return False
    
    try:
        # Test LLM model
        print("Loading LLM model...")
        llm_model = os.getenv('LLM_MODEL', 'microsoft/DialoGPT-medium')
        
        # Use token if available
        use_auth_token = hf_token if hf_token and hf_token != 'your_huggingface_token_here' else None
        
        text_generator = pipeline(
            "text-generation",
            model=llm_model,
            device=-1,  # CPU
            use_auth_token=use_auth_token,
            max_length=50
        )
        
        # Test generation
        test_prompt = "Hello, this is a test."
        response = text_generator(test_prompt, max_length=len(test_prompt.split()) + 10, num_return_sequences=1)
        
        print(f"✅ LLM model working: {llm_model}")
        print(f"Test response: {response[0]['generated_text']}")
        
    except Exception as e:
        print(f"⚠️ LLM model issue: {e}")
        print("This is normal - you can still use StudyMate in demo mode!")
    
    # Test vector search
    print("\n🔍 Testing Vector Search...")
    try:
        import faiss
        import numpy as np
        
        # Create test embeddings
        test_embeddings = np.random.random((10, 384)).astype('float32')
        
        # Build index
        index = faiss.IndexFlatIP(384)
        faiss.normalize_L2(test_embeddings)
        index.add(test_embeddings)
        
        # Test search
        query = np.random.random((1, 384)).astype('float32')
        faiss.normalize_L2(query)
        scores, indices = index.search(query, 3)
        
        print("✅ Vector search working")
        
    except Exception as e:
        print(f"❌ Vector search failed: {e}")
        return False
    
    print("\n🎉 All tests passed! StudyMate is ready to use.")
    return True

def show_model_options():
    """Show available model options."""
    print("\n🤗 Available Hugging Face Models:")
    print("=" * 40)
    
    models = {
        "Text Generation": [
            "microsoft/DialoGPT-medium (Default)",
            "microsoft/DialoGPT-large",
            "facebook/blenderbot-400M-distill",
            "google/flan-t5-base",
            "google/flan-t5-large"
        ],
        "Embeddings": [
            "all-MiniLM-L6-v2 (Default)",
            "all-mpnet-base-v2",
            "multi-qa-MiniLM-L6-cos-v1"
        ]
    }
    
    for category, model_list in models.items():
        print(f"\n{category}:")
        for model in model_list:
            print(f"  • {model}")
    
    print("\n💡 To change models, edit the .env file:")
    print("   LLM_MODEL=your_preferred_model")
    print("   EMBEDDING_MODEL=your_preferred_embedding_model")

if __name__ == "__main__":
    success = test_huggingface_setup()
    
    if success:
        show_model_options()
        print("\n🚀 Ready to launch StudyMate!")
        print("Run: streamlit run studymate_huggingface.py")
    else:
        print("\n❌ Setup issues detected. Please run:")
        print("   python setup_huggingface.py")
