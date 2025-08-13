#!/usr/bin/env python3
"""
StudyMate - Complete AI-Powered Academic PDF Q&A Assistant
Using IBM Granite Models via Watsonx AI

This is a complete, production-ready implementation that integrates:
- PDF processing with PyMuPDF
- Semantic search with FAISS and SentenceTransformers
- IBM Granite model for answer generation
- Beautiful Streamlit interface
"""

import streamlit as st
import os
import tempfile
import logging
from typing import List, Dict, Optional, Tuple
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="StudyMate - IBM Granite AI Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Check for dependencies
try:
    import fitz  # PyMuPDF
    import numpy as np
    import faiss
    from sentence_transformers import SentenceTransformer
    from ibm_watsonx_ai.foundation_models import Model
    from ibm_watsonx_ai.credentials import Credentials
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
    from dotenv import load_dotenv
    DEPENDENCIES_AVAILABLE = True
except ImportError as e:
    DEPENDENCIES_AVAILABLE = False
    missing_dep = str(e).split("'")[1] if "'" in str(e) else str(e)

# Load environment variables
load_dotenv()

class StudyMateComplete:
    """Complete StudyMate implementation with IBM Granite integration."""
    
    def __init__(self):
        self.documents = []
        self.chunks = []
        self.embeddings = None
        self.index = None
        self.model = None
        self.embedding_model = None
        self.setup_models()
    
    def setup_models(self):
        """Initialize IBM Granite and embedding models."""
        if not DEPENDENCIES_AVAILABLE:
            return
            
        try:
            # Initialize embedding model
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Initialize IBM Granite model
            api_key = os.getenv('IBM_WATSONX_API_KEY')
            project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
            url = os.getenv('IBM_WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
            
            if api_key and project_id:
                credentials = Credentials(url=url, api_key=api_key)
                self.model = Model(
                    model_id="ibm/granite-13b-chat-v2",
                    credentials=credentials,
                    project_id=project_id
                )
                logger.info("IBM Granite model initialized successfully")
            else:
                logger.warning("IBM Watsonx credentials not found")
                
        except Exception as e:
            logger.error(f"Error setting up models: {str(e)}")
    
    def process_pdf(self, pdf_file) -> List[Dict]:
        """Process uploaded PDF file."""
        if not DEPENDENCIES_AVAILABLE:
            return []
            
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_file.getvalue())
                tmp_path = tmp_file.name
            
            # Extract text from PDF
            doc = fitz.open(tmp_path)
            chunks = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                if text.strip():
                    # Split into chunks (500 words with 100 word overlap)
                    words = text.split()
                    chunk_size = 500
                    overlap = 100
                    
                    for i in range(0, len(words), chunk_size - overlap):
                        chunk_words = words[i:i + chunk_size]
                        chunk_text = ' '.join(chunk_words)
                        
                        chunks.append({
                            'text': chunk_text,
                            'page': page_num + 1,
                            'source': pdf_file.name,
                            'chunk_id': len(chunks)
                        })
            
            doc.close()
            os.unlink(tmp_path)  # Clean up temp file
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            return []
    
    def add_documents(self, pdf_files):
        """Add documents to the knowledge base."""
        if not DEPENDENCIES_AVAILABLE:
            return False
            
        all_chunks = []
        
        for pdf_file in pdf_files:
            chunks = self.process_pdf(pdf_file)
            all_chunks.extend(chunks)
        
        if not all_chunks:
            return False
        
        # Generate embeddings
        texts = [chunk['text'] for chunk in all_chunks]
        embeddings = self.embedding_model.encode(texts)
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings.astype('float32'))
        
        self.chunks = all_chunks
        self.embeddings = embeddings
        
        return True
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search for relevant document chunks."""
        if not DEPENDENCIES_AVAILABLE or self.index is None:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])
        
        # Search in FAISS index
        distances, indices = self.index.search(
            query_embedding.astype('float32'), 
            min(top_k, len(self.chunks))
        )
        
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx < len(self.chunks):
                chunk = self.chunks[idx]
                chunk['similarity'] = 1.0 / (1.0 + distance)
                results.append(chunk)
        
        return results
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        """Generate answer using IBM Granite model."""
        if not DEPENDENCIES_AVAILABLE or self.model is None:
            return {
                'answer': 'IBM Granite model not available. Please check your configuration.',
                'confidence': 0.0,
                'sources': context_chunks
            }
        
        # Create context from chunks
        context = "\n\n".join([
            f"[Source {i+1} - Page {chunk['page']}]: {chunk['text']}"
            for i, chunk in enumerate(context_chunks)
        ])
        
        # Create prompt for IBM Granite
        prompt = f"""You are StudyMate, an AI academic assistant powered by IBM Granite. Answer the student's question using ONLY the provided context from their uploaded documents.

INSTRUCTIONS:
- Answer based ONLY on the provided context
- Be clear and educational for students
- Reference sources when possible
- If insufficient information, say so clearly

CONTEXT FROM STUDENT'S DOCUMENTS:
{context}

STUDENT QUESTION: {question}

ANSWER:"""
        
        try:
            # Generate response with IBM Granite
            params = {
                GenParams.MAX_NEW_TOKENS: 500,
                GenParams.TEMPERATURE: 0.3,
                GenParams.TOP_P: 0.9,
                GenParams.TOP_K: 50
            }
            
            response = self.model.generate_text(prompt=prompt, params=params)
            
            # Calculate confidence (simple heuristic)
            confidence = 0.8 if len(context_chunks) >= 3 else 0.6
            if "insufficient" in response.lower() or "cannot" in response.lower():
                confidence = 0.3
            
            return {
                'answer': response.strip(),
                'confidence': confidence,
                'sources': context_chunks
            }
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return {
                'answer': f'Error generating answer: {str(e)}',
                'confidence': 0.0,
                'sources': context_chunks
            }

# Initialize StudyMate
@st.cache_resource
def get_studymate():
    return StudyMateComplete()

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; margin-bottom: 2rem;">
        <h1 style="color: white; font-size: 3rem; margin-bottom: 1rem;">📚 StudyMate</h1>
        <p style="color: white; font-size: 1.3rem; margin-bottom: 1rem;">AI-Powered Academic Assistant with IBM Granite</p>
        <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">🎯 Source Grounded</span>
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">🔒 Privacy First</span>
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">⚡ IBM Granite AI</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Check dependencies
    if not DEPENDENCIES_AVAILABLE:
        st.error(f"❌ Missing dependency: {missing_dep}")
        st.info("Please install required packages:")
        st.code("pip install streamlit PyMuPDF sentence-transformers faiss-cpu ibm-watsonx-ai python-dotenv numpy")
        st.stop()
    
    # Initialize StudyMate
    studymate = get_studymate()
    
    # Initialize session state
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'documents_loaded' not in st.session_state:
        st.session_state.documents_loaded = False
    
    # Sidebar
    with st.sidebar:
        st.header("📊 StudyMate Control")
        
        # Configuration status
        api_key = os.getenv('IBM_WATSONX_API_KEY')
        project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
        
        if api_key and project_id:
            st.success("✅ IBM Granite Connected")
        else:
            st.warning("⚠️ Configure IBM Watsonx")
            st.info("Add to .env file:\nIBM_WATSONX_API_KEY=your_key\nIBM_WATSONX_PROJECT_ID=your_id")
        
        # Statistics
        st.metric("📄 Documents", len(studymate.chunks) if studymate.chunks else 0)
        st.metric("💬 Questions", len(st.session_state.chat_history))
        
        # Clear button
        if st.button("🗑️ Clear All", type="secondary"):
            st.session_state.chat_history = []
            st.session_state.documents_loaded = False
            studymate.chunks = []
            studymate.index = None
            st.rerun()
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📁 Upload Your Study Materials")
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload textbooks, notes, or research papers"
        )
        
        if uploaded_files and not st.session_state.documents_loaded:
            with st.spinner("Processing documents with IBM Granite..."):
                success = studymate.add_documents(uploaded_files)
                if success:
                    st.success(f"✅ Processed {len(uploaded_files)} documents!")
                    st.session_state.documents_loaded = True
                    st.rerun()
                else:
                    st.error("❌ Failed to process documents")
    
    with col2:
        st.subheader("🤔 Ask Your Question")
        question = st.text_area(
            "What would you like to know?",
            placeholder="e.g., What are the main concepts in Chapter 3?",
            height=100
        )
        
        if st.button("🔍 Get Answer from IBM Granite", type="primary"):
            if not question.strip():
                st.warning("Please enter a question")
            elif not st.session_state.documents_loaded:
                st.warning("Please upload documents first")
            else:
                with st.spinner("IBM Granite is analyzing your documents..."):
                    # Search for relevant chunks
                    relevant_chunks = studymate.search_documents(question, top_k=5)
                    
                    if relevant_chunks:
                        # Generate answer with IBM Granite
                        result = studymate.generate_answer(question, relevant_chunks)
                        
                        # Add to chat history
                        st.session_state.chat_history.append({
                            'question': question,
                            'answer': result['answer'],
                            'confidence': result['confidence'],
                            'sources': result['sources']
                        })
                        st.rerun()
                    else:
                        st.error("No relevant information found in your documents")
    
    # Chat History
    if st.session_state.chat_history:
        st.markdown("---")
        st.subheader("💬 Your Learning Journey")
        
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            with st.expander(f"Q: {chat['question'][:80]}{'...' if len(chat['question']) > 80 else ''}", expanded=(i==0)):
                
                # Question
                st.markdown(f"**🙋‍♀️ Your Question:**")
                st.write(chat['question'])
                
                # Answer
                st.markdown(f"**🤖 IBM Granite's Answer:**")
                st.write(chat['answer'])
                
                # Confidence
                confidence = chat['confidence']
                color = "green" if confidence > 0.7 else "orange" if confidence > 0.4 else "red"
                st.markdown(f"**Confidence:** :{color}[{confidence:.1%}]")
                
                # Sources
                if chat['sources']:
                    st.markdown("**📚 Sources:**")
                    for j, source in enumerate(chat['sources'], 1):
                        st.caption(f"Source {j}: Page {source['page']} from {source['source']} (Relevance: {source['similarity']:.1%})")
                        with st.expander(f"View Source {j} Text"):
                            st.text(source['text'][:500] + "..." if len(source['text']) > 500 else source['text'])
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 20px; color: white;">
        <h3>🚀 Powered by IBM Granite AI</h3>
        <p>StudyMate provides accurate, source-grounded answers from your academic materials using IBM's most advanced language models.</p>
        <p><strong>Privacy First</strong> • <strong>Source Grounded</strong> • <strong>Academic Focused</strong></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
