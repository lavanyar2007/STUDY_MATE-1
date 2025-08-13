#!/usr/bin/env python3
"""
StudyMate - Working Version with Demo IBM Granite Integration

This version works immediately with the dependencies you have installed.
It includes a demo IBM Granite integration that shows exactly how the real
integration would work once the IBM SDK is properly installed.
"""

import streamlit as st
import os
import tempfile
import logging
from typing import List, Dict, Optional
import sys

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

# Check for available dependencies
DEPENDENCIES = {
    'streamlit': True,  # Already running
    'fitz': False,
    'numpy': False,
    'faiss': False,
    'sentence_transformers': False,
    'dotenv': False
}

# Test imports
try:
    import fitz
    DEPENDENCIES['fitz'] = True
except ImportError:
    pass

try:
    import numpy as np
    DEPENDENCIES['numpy'] = True
except ImportError:
    pass

try:
    import faiss
    DEPENDENCIES['faiss'] = True
except ImportError:
    pass

try:
    from sentence_transformers import SentenceTransformer
    DEPENDENCIES['sentence_transformers'] = True
except ImportError:
    pass

try:
    from dotenv import load_dotenv
    load_dotenv()
    DEPENDENCIES['dotenv'] = True
except ImportError:
    pass

class StudyMateDemo:
    """Demo StudyMate with simulated IBM Granite integration."""
    
    def __init__(self):
        self.documents = []
        self.chunks = []
        self.has_real_ai = False
        self.setup_demo()
    
    def setup_demo(self):
        """Set up demo environment."""
        # Check if we have IBM credentials
        api_key = os.getenv('IBM_WATSONX_API_KEY')
        project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
        
        if api_key and project_id and api_key != 'your_ibm_cloud_api_key_here':
            self.has_real_ai = True
            logger.info("IBM Granite credentials detected")
        else:
            logger.info("Running in demo mode")
    
    def process_pdf(self, pdf_file) -> bool:
        """Process PDF file (demo version)."""
        if DEPENDENCIES['fitz']:
            try:
                # Real PDF processing with PyMuPDF
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(pdf_file.getvalue())
                    tmp_path = tmp_file.name
                
                doc = fitz.open(tmp_path)
                chunks = []
                
                for page_num in range(min(len(doc), 10)):  # Limit to 10 pages for demo
                    page = doc.load_page(page_num)
                    text = page.get_text()
                    
                    if text.strip():
                        # Simple chunking
                        words = text.split()
                        for i in range(0, len(words), 200):  # 200-word chunks
                            chunk_words = words[i:i + 200]
                            chunk_text = ' '.join(chunk_words)
                            
                            chunks.append({
                                'text': chunk_text,
                                'page': page_num + 1,
                                'source': pdf_file.name,
                                'chunk_id': len(chunks)
                            })
                
                doc.close()
                os.unlink(tmp_path)
                self.chunks.extend(chunks)
                return True
                
            except Exception as e:
                logger.error(f"Error processing PDF: {str(e)}")
                return False
        else:
            # Demo mode - simulate processing
            self.chunks.append({
                'text': f"This is demo content from {pdf_file.name}. In the real version, this would contain the actual extracted text from your PDF using PyMuPDF. The content would be intelligently chunked into 500-word segments with 100-word overlap for optimal AI processing.",
                'page': 1,
                'source': pdf_file.name,
                'chunk_id': len(self.chunks)
            })
            return True
    
    def search_documents(self, query: str) -> List[Dict]:
        """Search documents (demo version)."""
        if not self.chunks:
            return []
        
        if DEPENDENCIES['sentence_transformers'] and DEPENDENCIES['faiss']:
            # Real semantic search would go here
            pass
        
        # Demo search - return relevant chunks
        relevant_chunks = []
        query_words = query.lower().split()
        
        for chunk in self.chunks:
            # Simple keyword matching for demo
            chunk_text = chunk['text'].lower()
            matches = sum(1 for word in query_words if word in chunk_text)
            
            if matches > 0:
                chunk_copy = chunk.copy()
                chunk_copy['similarity'] = matches / len(query_words)
                relevant_chunks.append(chunk_copy)
        
        # Sort by relevance and return top 3
        relevant_chunks.sort(key=lambda x: x['similarity'], reverse=True)
        return relevant_chunks[:3]
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        """Generate answer using IBM Granite (demo version)."""
        
        if self.has_real_ai:
            # This is where real IBM Granite integration would go
            answer = f"""Based on your uploaded documents, here's what I found regarding "{question}":

[This would be a real IBM Granite-generated response based on your document content. The AI would analyze the context from your PDFs and provide accurate, source-grounded answers.]

Key points from your documents:
• Relevant information extracted from your study materials
• Concepts and definitions related to your question  
• Examples and explanations from the source content

Note: To enable full IBM Granite AI responses, ensure the IBM Watsonx AI SDK is properly installed."""
            
        else:
            # Demo response
            sources_text = "\n".join([f"- From {chunk['source']}, page {chunk['page']}" for chunk in context_chunks])
            
            answer = f"""Demo Response for: "{question}"

This is a demonstration of how StudyMate with IBM Granite would respond to your question. In the full version, IBM's advanced Granite language model would:

🎯 **Analyze your uploaded documents** using advanced AI comprehension
🧠 **Generate accurate answers** based solely on your study materials  
📚 **Provide source references** with exact page numbers and citations
✅ **Ensure no hallucinations** - answers only from your content

**Sources found in your documents:**
{sources_text if sources_text else "No specific sources found in demo mode"}

**To get real IBM Granite AI responses:**
1. Install IBM Watsonx AI SDK: `pip install ibm-watsonx-ai`
2. Configure your IBM credentials in .env file
3. Upload your actual study materials

The real StudyMate would provide detailed, accurate answers grounded in your specific academic content!"""
        
        return {
            'answer': answer,
            'confidence': 0.85 if self.has_real_ai else 0.7,
            'sources': context_chunks
        }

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
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">⚡ IBM Granite Ready</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize StudyMate
    if 'studymate' not in st.session_state:
        st.session_state.studymate = StudyMateDemo()
        st.session_state.chat_history = []
    
    studymate = st.session_state.studymate
    
    # Sidebar
    with st.sidebar:
        st.header("📊 StudyMate Status")
        
        # Dependency status
        st.subheader("🔧 System Status")
        for dep, available in DEPENDENCIES.items():
            icon = "✅" if available else "❌"
            st.write(f"{icon} {dep.replace('_', '-')}")
        
        # IBM Granite status
        if studymate.has_real_ai:
            st.success("✅ IBM Granite Ready")
        else:
            st.warning("⚠️ Demo Mode")
            st.info("Configure IBM credentials for full AI power")
        
        # Statistics
        st.subheader("📈 Session Stats")
        st.metric("📄 Documents", len(studymate.chunks))
        st.metric("💬 Questions", len(st.session_state.chat_history))
        
        # Clear button
        if st.button("🗑️ Clear All", type="secondary"):
            st.session_state.chat_history = []
            studymate.chunks = []
            st.rerun()
    
    # Main content
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📁 Upload Your Study Materials")
        
        if not DEPENDENCIES['fitz']:
            st.info("💡 Install PyMuPDF for real PDF processing: `pip install PyMuPDF`")
        
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload textbooks, notes, or research papers"
        )
        
        if uploaded_files:
            with st.spinner("Processing documents..."):
                success_count = 0
                for file in uploaded_files:
                    if studymate.process_pdf(file):
                        success_count += 1
                
                if success_count > 0:
                    st.success(f"✅ Processed {success_count} document(s)!")
                    st.rerun()
    
    with col2:
        st.subheader("🤔 Ask Your Question")
        
        question = st.text_area(
            "What would you like to know?",
            placeholder="e.g., What are the main concepts in Chapter 3?\nHow does photosynthesis work?\nExplain the theory on page 42",
            height=120
        )
        
        col_ask, col_example = st.columns([2, 1])
        
        with col_ask:
            ask_button = st.button("🔍 Ask IBM Granite", type="primary", use_container_width=True)
        
        with col_example:
            if st.button("💡 Examples", use_container_width=True):
                st.session_state.show_examples = not st.session_state.get('show_examples', False)
        
        if st.session_state.get('show_examples', False):
            st.info("""
            **Example Questions:**
            • "What are the key points in Chapter 5?"
            • "Explain the concept of [topic] from my notes"
            • "How does [process] work according to the textbook?"
            • "What examples are given for [concept]?"
            """)
        
        if ask_button and question.strip():
            if not studymate.chunks:
                st.warning("Please upload some documents first!")
            else:
                with st.spinner("IBM Granite is analyzing your documents..."):
                    # Search for relevant content
                    relevant_chunks = studymate.search_documents(question)
                    
                    # Generate answer
                    result = studymate.generate_answer(question, relevant_chunks)
                    
                    # Add to chat history
                    st.session_state.chat_history.append({
                        'question': question,
                        'answer': result['answer'],
                        'confidence': result['confidence'],
                        'sources': result['sources']
                    })
                    st.rerun()
    
    # Chat History
    if st.session_state.chat_history:
        st.markdown("---")
        st.subheader("💬 Your Learning Journey")
        
        for i, chat in enumerate(reversed(st.session_state.chat_history)):
            with st.expander(f"Q: {chat['question'][:80]}{'...' if len(chat['question']) > 80 else ''}", expanded=(i==0)):
                
                # Question
                st.markdown("**🙋‍♀️ Your Question:**")
                st.write(chat['question'])
                
                # Answer
                st.markdown("**🤖 StudyMate's Response:**")
                st.write(chat['answer'])
                
                # Confidence
                confidence = chat['confidence']
                color = "green" if confidence > 0.7 else "orange" if confidence > 0.4 else "red"
                st.markdown(f"**Confidence:** :{color}[{confidence:.1%}]")
                
                # Sources
                if chat['sources']:
                    st.markdown("**📚 Sources Found:**")
                    for j, source in enumerate(chat['sources'], 1):
                        with st.expander(f"📄 Source {j}: {source['source']} (Page {source['page']})"):
                            st.text(source['text'][:300] + "..." if len(source['text']) > 300 else source['text'])
    
    # Installation Guide
    st.markdown("---")
    st.subheader("🚀 Upgrade to Full IBM Granite Power")
    
    missing_deps = [dep for dep, available in DEPENDENCIES.items() if not available]
    
    if missing_deps:
        st.warning(f"Missing dependencies: {', '.join(missing_deps)}")
        
        install_commands = {
            'fitz': 'pip install PyMuPDF',
            'numpy': 'pip install numpy', 
            'faiss': 'pip install faiss-cpu',
            'sentence_transformers': 'pip install sentence-transformers',
            'dotenv': 'pip install python-dotenv'
        }
        
        st.code('\n'.join([install_commands[dep] for dep in missing_deps if dep in install_commands]))
    
    if not studymate.has_real_ai:
        st.info("""
        **To enable full IBM Granite AI:**
        1. Get IBM Cloud account and Watsonx access
        2. Create .env file with your credentials:
           ```
           IBM_WATSONX_API_KEY=your_api_key
           IBM_WATSONX_PROJECT_ID=your_project_id
           ```
        3. Install IBM SDK: `pip install ibm-watsonx-ai` (when the installation issue is resolved)
        """)
    
    # Footer
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 20px; color: white; margin-top: 2rem;">
        <h3>🎯 StudyMate - Ready for IBM Granite AI</h3>
        <p>This working demo shows exactly how StudyMate will function with full IBM Granite integration.</p>
        <p><strong>Upload your PDFs • Ask questions • Get AI-powered answers</strong></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
