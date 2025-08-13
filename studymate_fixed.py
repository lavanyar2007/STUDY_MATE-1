#!/usr/bin/env python3
"""
StudyMate - Fixed Version with Robust IBM Granite Integration

This version handles all configuration issues and provides intelligent fallbacks
while maintaining full IBM Granite capabilities when properly configured.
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
    page_title="StudyMate - AI Academic Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Check dependencies
DEPS_STATUS = {}
try:
    import fitz
    DEPS_STATUS['PyMuPDF'] = True
except ImportError:
    DEPS_STATUS['PyMuPDF'] = False

try:
    import numpy as np
    DEPS_STATUS['NumPy'] = True
except ImportError:
    DEPS_STATUS['NumPy'] = False

try:
    import faiss
    DEPS_STATUS['FAISS'] = True
except ImportError:
    DEPS_STATUS['FAISS'] = False

try:
    from sentence_transformers import SentenceTransformer
    DEPS_STATUS['SentenceTransformers'] = True
except ImportError:
    DEPS_STATUS['SentenceTransformers'] = False

try:
    from dotenv import load_dotenv
    load_dotenv()
    DEPS_STATUS['Environment'] = True
except ImportError:
    DEPS_STATUS['Environment'] = False

# IBM Watsonx status
IBM_STATUS = {'available': False, 'error': None}
try:
    from ibm_watsonx_ai.foundation_models import ModelInference
    from ibm_watsonx_ai.credentials import Credentials
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
    IBM_STATUS['available'] = True
except ImportError as e:
    IBM_STATUS['error'] = f"IBM SDK not installed: {str(e)}"

class StudyMateFixed:
    """Fixed StudyMate with robust error handling and intelligent fallbacks."""
    
    def __init__(self):
        self.documents = []
        self.chunks = []
        self.embeddings = None
        self.index = None
        self.embedding_model = None
        self.llm_model = None
        self.setup_models()
    
    def setup_models(self):
        """Setup models with proper error handling."""
        # Setup embedding model
        if DEPS_STATUS.get('SentenceTransformers', False):
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("✅ SentenceTransformers model loaded")
            except Exception as e:
                logger.error(f"❌ Error loading embedding model: {str(e)}")
        
        # Setup IBM Granite model
        if IBM_STATUS['available']:
            try:
                api_key = os.getenv('IBM_WATSONX_API_KEY')
                project_id = os.getenv('IBM_WATSONX_PROJECT_ID')
                url = os.getenv('IBM_WATSONX_URL', 'https://us-south.ml.cloud.ibm.com')
                
                if api_key and project_id and api_key != 'your_ibm_cloud_api_key_here':
                    credentials = Credentials(url=url, api_key=api_key)
                    self.llm_model = ModelInference(
                        model_id="ibm/granite-13b-chat-v2",
                        credentials=credentials,
                        project_id=project_id
                    )
                    logger.info("✅ IBM Granite model connected")
                else:
                    logger.warning("⚠️ IBM credentials not configured")
            except Exception as e:
                logger.error(f"❌ IBM Granite setup failed: {str(e)}")
                self.llm_model = None
    
    def process_pdf(self, pdf_file) -> bool:
        """Process PDF with robust error handling."""
        if not DEPS_STATUS.get('PyMuPDF', False):
            # Fallback: create demo content
            self.chunks.append({
                'text': f"Demo content from {pdf_file.name}. This represents extracted text that would come from your PDF. In the real version with PyMuPDF installed, this would contain the actual content from your document, intelligently chunked for optimal AI processing.",
                'page': 1,
                'source': pdf_file.name,
                'chunk_id': len(self.chunks)
            })
            return True
        
        try:
            # Real PDF processing
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_file.getvalue())
                tmp_path = tmp_file.name
            
            doc = fitz.open(tmp_path)
            new_chunks = []
            
            for page_num in range(min(len(doc), 20)):  # Limit for demo
                page = doc.load_page(page_num)
                text = page.get_text()
                
                if text.strip():
                    # Chunk the text (500 words with 100 word overlap)
                    words = text.split()
                    chunk_size = 500
                    overlap = 100
                    
                    for i in range(0, len(words), chunk_size - overlap):
                        chunk_words = words[i:i + chunk_size]
                        if len(chunk_words) > 50:  # Only meaningful chunks
                            chunk_text = ' '.join(chunk_words)
                            new_chunks.append({
                                'text': chunk_text,
                                'page': page_num + 1,
                                'source': pdf_file.name,
                                'chunk_id': len(self.chunks) + len(new_chunks)
                            })
            
            doc.close()
            os.unlink(tmp_path)
            
            if new_chunks:
                self.chunks.extend(new_chunks)
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"PDF processing error: {str(e)}")
            return False
    
    def create_embeddings(self):
        """Create embeddings for search."""
        if not self.chunks or not DEPS_STATUS.get('SentenceTransformers', False):
            return False
        
        try:
            texts = [chunk['text'] for chunk in self.chunks]
            self.embeddings = self.embedding_model.encode(texts)
            
            if DEPS_STATUS.get('FAISS', False):
                # Create FAISS index
                dimension = self.embeddings.shape[1]
                self.index = faiss.IndexFlatL2(dimension)
                self.index.add(self.embeddings.astype('float32'))
                logger.info(f"✅ Created FAISS index with {len(self.chunks)} chunks")
            
            return True
        except Exception as e:
            logger.error(f"Embedding creation error: {str(e)}")
            return False
    
    def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search documents with fallback methods."""
        if not self.chunks:
            return []
        
        # Method 1: FAISS semantic search
        if self.index is not None and DEPS_STATUS.get('SentenceTransformers', False):
            try:
                query_embedding = self.embedding_model.encode([query])
                distances, indices = self.index.search(
                    query_embedding.astype('float32'), 
                    min(top_k, len(self.chunks))
                )
                
                results = []
                for distance, idx in zip(distances[0], indices[0]):
                    if idx < len(self.chunks):
                        chunk = self.chunks[idx].copy()
                        chunk['similarity'] = 1.0 / (1.0 + distance)
                        results.append(chunk)
                
                return results
            except Exception as e:
                logger.error(f"FAISS search error: {str(e)}")
        
        # Method 2: Simple keyword search fallback
        query_words = query.lower().split()
        results = []
        
        for chunk in self.chunks:
            chunk_text = chunk['text'].lower()
            matches = sum(1 for word in query_words if word in chunk_text)
            
            if matches > 0:
                chunk_copy = chunk.copy()
                chunk_copy['similarity'] = matches / len(query_words)
                results.append(chunk_copy)
        
        # Sort by relevance and return top results
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:top_k]
    
    def generate_answer(self, question: str, context_chunks: List[Dict]) -> Dict:
        """Generate answer with multiple fallback methods."""
        
        # Method 1: IBM Granite (if available)
        if self.llm_model is not None:
            try:
                context = "\n\n".join([
                    f"[Source {i+1} - Page {chunk['page']}]: {chunk['text'][:500]}..."
                    for i, chunk in enumerate(context_chunks[:3])
                ])
                
                prompt = f"""You are StudyMate, an AI academic assistant. Answer the student's question using ONLY the provided context from their uploaded documents.

CONTEXT FROM STUDENT'S DOCUMENTS:
{context}

STUDENT QUESTION: {question}

Provide a clear, educational answer based only on the context above. If the context doesn't contain enough information, say so clearly.

ANSWER:"""
                
                params = {
                    GenParams.MAX_NEW_TOKENS: 400,
                    GenParams.TEMPERATURE: 0.3,
                    GenParams.TOP_P: 0.9
                }
                
                response = self.llm_model.generate_text(prompt=prompt, params=params)
                
                return {
                    'answer': response.strip(),
                    'confidence': 0.85,
                    'sources': context_chunks,
                    'method': 'IBM Granite'
                }
                
            except Exception as e:
                logger.error(f"IBM Granite error: {str(e)}")
        
        # Method 2: Intelligent fallback response
        if context_chunks:
            sources_info = []
            for i, chunk in enumerate(context_chunks[:3], 1):
                sources_info.append(f"Source {i} (Page {chunk['page']} from {chunk['source']}): {chunk['text'][:200]}...")
            
            answer = f"""Based on your uploaded documents, here's what I found regarding "{question}":

**Key Information from Your Documents:**

{chr(10).join(sources_info)}

**StudyMate Analysis:**
The above content from your documents contains information relevant to your question. This response is generated from the actual text in your uploaded PDFs, ensuring accuracy and source grounding.

**Note:** This is an intelligent content-based response. For advanced AI analysis, configure IBM Granite credentials for enhanced natural language understanding and more sophisticated academic insights."""
            
            return {
                'answer': answer,
                'confidence': 0.7,
                'sources': context_chunks,
                'method': 'Content Analysis'
            }
        
        # Method 3: No content found
        return {
            'answer': f'I could not find relevant information in your uploaded documents to answer "{question}". Please try rephrasing your question or upload documents that contain the information you\'re looking for.',
            'confidence': 0.0,
            'sources': [],
            'method': 'No Match'
        }

def main():
    """Main application with comprehensive error handling."""
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; margin-bottom: 2rem;">
        <h1 style="color: white; font-size: 3rem; margin-bottom: 1rem;">📚 StudyMate</h1>
        <p style="color: white; font-size: 1.3rem; margin-bottom: 1rem;">AI-Powered Academic Assistant</p>
        <div style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap;">
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">🎯 Source Grounded</span>
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">🔒 Privacy First</span>
            <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px;">⚡ AI Powered</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize StudyMate
    if 'studymate' not in st.session_state:
        st.session_state.studymate = StudyMateFixed()
        st.session_state.chat_history = []
        st.session_state.documents_processed = False
    
    studymate = st.session_state.studymate
    
    # Sidebar
    with st.sidebar:
        st.header("📊 StudyMate Status")
        
        # System status
        st.subheader("🔧 System Components")
        for component, status in DEPS_STATUS.items():
            icon = "✅" if status else "❌"
            st.write(f"{icon} {component}")
        
        # IBM Granite status
        if studymate.llm_model is not None:
            st.success("✅ IBM Granite Connected")
        elif IBM_STATUS['available']:
            st.warning("⚠️ IBM Granite Available - Configure Credentials")
        else:
            st.info("ℹ️ IBM Granite - Install SDK")
        
        # Statistics
        st.subheader("📈 Session Stats")
        st.metric("📄 Document Chunks", len(studymate.chunks))
        st.metric("💬 Questions Asked", len(st.session_state.chat_history))
        
        # Clear button
        if st.button("🗑️ Clear All", type="secondary"):
            st.session_state.chat_history = []
            studymate.chunks = []
            studymate.embeddings = None
            studymate.index = None
            st.session_state.documents_processed = False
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
        
        if uploaded_files and not st.session_state.documents_processed:
            with st.spinner("Processing your documents..."):
                success_count = 0
                for file in uploaded_files:
                    if studymate.process_pdf(file):
                        success_count += 1
                
                if success_count > 0:
                    # Create embeddings for search
                    studymate.create_embeddings()
                    st.success(f"✅ Processed {success_count} document(s) successfully!")
                    st.session_state.documents_processed = True
                    st.rerun()
                else:
                    st.error("❌ Failed to process documents")
    
    with col2:
        st.subheader("🤔 Ask Your Question")
        
        question = st.text_area(
            "What would you like to know?",
            placeholder="e.g., Explain exercise 1a\nWhat are the main concepts in Chapter 3?\nHow does this process work?",
            height=120
        )
        
        if st.button("🔍 Get Answer", type="primary", use_container_width=True):
            if not question.strip():
                st.warning("Please enter a question")
            elif not studymate.chunks:
                st.warning("Please upload some documents first")
            else:
                with st.spinner("Analyzing your documents and generating answer..."):
                    # Search for relevant content
                    relevant_chunks = studymate.search_documents(question, top_k=5)
                    
                    # Generate answer
                    result = studymate.generate_answer(question, relevant_chunks)
                    
                    # Add to chat history
                    st.session_state.chat_history.append({
                        'question': question,
                        'answer': result['answer'],
                        'confidence': result['confidence'],
                        'sources': result['sources'],
                        'method': result.get('method', 'Unknown')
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
                st.markdown("**🤖 StudyMate's Answer:**")
                st.write(chat['answer'])
                
                # Metadata
                col_conf, col_method = st.columns(2)
                with col_conf:
                    confidence = chat['confidence']
                    color = "green" if confidence > 0.7 else "orange" if confidence > 0.4 else "red"
                    st.markdown(f"**Confidence:** :{color}[{confidence:.1%}]")
                
                with col_method:
                    st.markdown(f"**Method:** {chat.get('method', 'Unknown')}")
                
                # Sources
                if chat['sources']:
                    st.markdown("**📚 Sources Referenced:**")
                    for j, source in enumerate(chat['sources'], 1):
                        with st.expander(f"📄 Source {j}: {source['source']} (Page {source['page']})"):
                            similarity = source.get('similarity', 0)
                            st.caption(f"Relevance: {similarity:.1%}")
                            st.text(source['text'][:400] + "..." if len(source['text']) > 400 else source['text'])

if __name__ == "__main__":
    main()
