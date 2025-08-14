#!/usr/bin/env python3
"""
StudyMate with Hugging Face Integration
AI-Powered Academic PDF Q&A Assistant using Hugging Face Transformers
"""

import streamlit as st
import os
import logging
from typing import List, Dict, Optional, Tuple
import numpy as np
from dotenv import load_dotenv
import fitz  # PyMuPDF
from dataclasses import dataclass
import re

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Check for dependencies
DEPENDENCIES_AVAILABLE = True
try:
    from sentence_transformers import SentenceTransformer
    import faiss
    from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
    import torch
except ImportError as e:
    DEPENDENCIES_AVAILABLE = False
    logger.error(f"Missing dependencies: {str(e)}")

@dataclass
class DocumentChunk:
    """Represents a chunk of text from a document."""
    text: str
    page_number: int
    document_name: str
    chunk_id: str

class HuggingFaceStudyMate:
    """StudyMate powered by Hugging Face Transformers."""
    
    def __init__(self):
        self.documents = []
        self.chunks = []
        self.embeddings = None
        self.index = None
        self.embedding_model = None
        self.llm_pipeline = None
        self.setup_models()
    
    def setup_models(self):
        """Initialize Hugging Face models."""
        if not DEPENDENCIES_AVAILABLE:
            st.error("❌ Required dependencies not installed. Please install: transformers, sentence-transformers, torch, faiss-cpu")
            return
        
        try:
            # Initialize embedding model
            embedding_model_name = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
            self.embedding_model = SentenceTransformer(embedding_model_name)
            logger.info(f"✅ Embedding model loaded: {embedding_model_name}")
            
            # Initialize LLM model
            llm_model_name = os.getenv('LLM_MODEL', 'microsoft/DialoGPT-medium')
            hf_token = os.getenv('HUGGINGFACE_API_TOKEN')
            
            # Check if we have a token for private models
            use_auth_token = hf_token if hf_token and hf_token != 'your_huggingface_token_here' else None
            
            # Initialize text generation pipeline with better settings
            device = 0 if torch.cuda.is_available() else -1
            self.llm_pipeline = pipeline(
                "text-generation",
                model=llm_model_name,
                tokenizer=llm_model_name,
                device=device,
                use_auth_token=use_auth_token,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                do_sample=True,
                temperature=0.7,
                pad_token_id=50256,
                truncation=True,
                max_new_tokens=200  # Set reasonable limit for new tokens
            )
            
            logger.info(f"✅ LLM model loaded: {llm_model_name}")
            st.success(f"🤗 Hugging Face AI Connected! Using {llm_model_name}")
            
        except Exception as e:
            logger.error(f"❌ Model setup failed: {str(e)}")
            st.error(f"❌ Model setup failed: {str(e)}")
            # Fallback to demo mode
            self.llm_pipeline = None
    
    def process_pdf(self, pdf_file) -> List[DocumentChunk]:
        """Extract and chunk text from PDF."""
        chunks = []
        
        try:
            # Read PDF
            pdf_document = fitz.open(stream=pdf_file.read(), filetype="pdf")
            
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                text = page.get_text()
                
                # Clean and chunk text
                cleaned_text = self.clean_text(text)
                if cleaned_text.strip():
                    page_chunks = self.chunk_text(cleaned_text, page_num + 1, pdf_file.name)
                    chunks.extend(page_chunks)
            
            pdf_document.close()
            logger.info(f"Processed {pdf_file.name}: {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_file.name}: {str(e)}")
            st.error(f"Error processing {pdf_file.name}: {str(e)}")
        
        return chunks
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'"]+', '', text)
        return text.strip()
    
    def chunk_text(self, text: str, page_num: int, doc_name: str) -> List[DocumentChunk]:
        """Split text into chunks."""
        chunk_size = 500
        overlap = 100
        chunks = []
        
        words = text.split()
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            if len(chunk_text.strip()) > 50:  # Only keep substantial chunks
                chunk_id = f"{doc_name}_page{page_num}_chunk{len(chunks)}"
                chunks.append(DocumentChunk(
                    text=chunk_text,
                    page_number=page_num,
                    document_name=doc_name,
                    chunk_id=chunk_id
                ))
        
        return chunks
    
    def build_vector_index(self):
        """Build FAISS vector index from document chunks."""
        if not self.chunks or not self.embedding_model:
            return
        
        try:
            # Generate embeddings
            texts = [chunk.text for chunk in self.chunks]
            embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
            
            # Build FAISS index
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            self.index.add(embeddings.astype('float32'))
            
            self.embeddings = embeddings
            logger.info(f"Built vector index with {len(self.chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Error building vector index: {str(e)}")
            st.error(f"Error building search index: {str(e)}")
    
    def search_relevant_chunks(self, query: str, top_k: int = 8) -> List[DocumentChunk]:
        """Search for relevant document chunks with enhanced keyword matching for definitions."""
        if not self.index or not self.embedding_model:
            return []

        try:
            # Extract key terms from the query
            query_lower = query.lower().strip()
            key_terms = []

            # Extract the main term being asked about
            if 'what is' in query_lower:
                term = query_lower.replace('what is', '').strip().rstrip('?').strip()
                key_terms.append(term)
            elif 'define' in query_lower:
                term = query_lower.replace('define', '').strip().rstrip('?').strip()
                key_terms.append(term)
            elif 'difference between' in query_lower:
                after_diff = query_lower.split('difference between')[1].strip().rstrip('?')
                terms = [t.strip() for t in after_diff.replace(' and ', '|').split('|')]
                key_terms.extend(terms)
            else:
                # Extract meaningful words (exclude common question words)
                stop_words = {'what', 'is', 'the', 'a', 'an', 'when', 'where', 'how', 'why', 'do', 'does', 'can', 'will', 'would', 'should', 'could', '?'}
                key_terms = [word for word in query_lower.split() if word not in stop_words and len(word) > 2]

            # Prioritize chunks that contain exact key terms
            exact_matches = []
            partial_matches = []

            for chunk in self.chunks:
                chunk_text_lower = chunk.text.lower()

                # Check for exact term matches (especially for definitions)
                exact_score = 0
                for term in key_terms:
                    if term in chunk_text_lower:
                        # Higher score if it's a definition (contains colon after the term)
                        if f"{term}:" in chunk_text_lower:
                            exact_score += 10
                        else:
                            exact_score += 5

                if exact_score > 0:
                    exact_matches.append((chunk, exact_score))
                else:
                    # Check for partial matches
                    partial_score = sum(1 for term in key_terms for word in term.split() if word in chunk_text_lower)
                    if partial_score > 0:
                        partial_matches.append((chunk, partial_score))

            # Sort by relevance
            exact_matches.sort(key=lambda x: x[1], reverse=True)
            partial_matches.sort(key=lambda x: x[1], reverse=True)

            # Combine results, prioritizing exact matches
            result_chunks = []

            # Add exact matches first
            for chunk, score in exact_matches[:top_k]:
                result_chunks.append(chunk)

            # Fill remaining slots with partial matches
            remaining_slots = top_k - len(result_chunks)
            for chunk, score in partial_matches[:remaining_slots]:
                if chunk not in result_chunks:
                    result_chunks.append(chunk)

            # If we still don't have enough, use semantic search as fallback
            if len(result_chunks) < top_k:
                try:
                    query_embedding = self.embedding_model.encode([query])
                    faiss.normalize_L2(query_embedding)
                    scores, indices = self.index.search(query_embedding.astype('float32'), top_k)

                    for i, idx in enumerate(indices[0]):
                        if idx < len(self.chunks) and len(result_chunks) < top_k:
                            chunk = self.chunks[idx]
                            if chunk not in result_chunks:
                                result_chunks.append(chunk)
                except Exception as e:
                    logger.warning(f"Semantic search fallback failed: {e}")

            return result_chunks[:top_k]

        except Exception as e:
            logger.error(f"Error searching chunks: {str(e)}")
            return []
    
    def generate_answer(self, question: str, relevant_chunks: List[DocumentChunk]) -> str:
        """Return exact content from documents matching the user's question."""
        if not relevant_chunks:
            return "No relevant information found in the uploaded documents."

        question_lower = question.lower().strip()

        # Handle definition questions (What is X?, Define X)
        if any(phrase in question_lower for phrase in ['what is', 'define']):
            # Extract the term being asked about
            term = ""
            if 'what is' in question_lower:
                term = question_lower.replace('what is', '').strip().rstrip('?').strip()
            elif 'define' in question_lower:
                term = question_lower.replace('define', '').strip().rstrip('?').strip()

            # Look for the exact definition in the text
            for chunk in relevant_chunks:
                text = chunk.text

                # Split by sentences and look for definitions
                sentences = text.split('.')
                for i, sentence in enumerate(sentences):
                    sentence_clean = sentence.strip()

                    # Look for definition pattern: "Term: Definition"
                    if ':' in sentence_clean and term.lower() in sentence_clean.lower():
                        # Found a definition - get the complete definition
                        definition_text = sentence_clean

                        # If the definition continues to the next sentence, include it
                        if i + 1 < len(sentences) and len(sentences[i + 1].strip()) > 10:
                            next_sentence = sentences[i + 1].strip()
                            # Check if next sentence is part of the definition (starts with lowercase or continues the thought)
                            if (next_sentence and
                                (next_sentence[0].islower() or
                                 any(word in next_sentence.lower() for word in ['it', 'this', 'the', 'they', 'involves', 'requires']))):
                                definition_text += ". " + next_sentence

                        return f"**📍 From {chunk.document_name} (Page {chunk.page_number}):**\n\n{definition_text}."

                # If no colon definition found, look for sentences that explain the term
                for sentence in sentences:
                    sentence_clean = sentence.strip()
                    if (term.lower() in sentence_clean.lower() and
                        len(sentence_clean) > 30 and
                        any(word in sentence_clean.lower() for word in ['is', 'are', 'involves', 'means', 'refers'])):
                        return f"**📍 From {chunk.document_name} (Page {chunk.page_number}):**\n\n{sentence_clean}."

        # Handle comparison questions
        elif any(phrase in question_lower for phrase in ['difference between', 'how is', 'different']):
            # Extract terms being compared with better parsing
            terms = []
            if 'difference between' in question_lower:
                after_diff = question_lower.split('difference between')[1].strip().rstrip('?')
                # Handle various formats: "X and Y", "X and Y listening", etc.
                if ' and ' in after_diff:
                    parts = after_diff.split(' and ')
                    term1 = parts[0].strip()
                    term2 = parts[1].strip()

                    # Clean up terms - remove "listening" if it's at the end
                    if term1.endswith(' listening'):
                        term1 = term1.replace(' listening', '').strip()
                    if term2.endswith(' listening'):
                        term2 = term2.replace(' listening', '').strip()

                    terms = [term1, term2]

            elif 'how is' in question_lower and 'different' in question_lower:
                # Extract terms from "how is X different from Y"
                parts = question_lower.replace('how is', '').replace('different from', '|').strip().rstrip('?')
                terms = [t.strip() for t in parts.split('|')]

            print(f"DEBUG: Extracted terms for comparison: {terms}")  # Debug output

            # Find definitions of both terms for comparison
            definitions = []
            term_found = {}

            for chunk in relevant_chunks:
                text = chunk.text
                sentences = text.split('.')

                for sentence in sentences:
                    sentence_clean = sentence.strip()

                    # Look for each term specifically
                    for term in terms:
                        if term not in term_found:  # Only if we haven't found this term yet
                            # Look for definition patterns
                            term_patterns = [
                                f"{term} listening:",
                                f"{term.title()} listening:",
                                f"{term.upper()} LISTENING:",
                                f"{term} listening is",
                                f"{term.title()} listening is"
                            ]

                            for pattern in term_patterns:
                                if pattern.lower() in sentence_clean.lower():
                                    # Found a definition for this term
                                    definition_text = sentence_clean

                                    # Get the next sentence too if it continues the definition
                                    sentence_idx = sentences.index(sentence)
                                    if sentence_idx + 1 < len(sentences):
                                        next_sentence = sentences[sentence_idx + 1].strip()
                                        if (next_sentence and len(next_sentence) > 10 and
                                            (next_sentence[0].islower() or
                                             any(word in next_sentence.lower() for word in ['it', 'this', 'the', 'they']))):
                                            definition_text += ". " + next_sentence

                                    definitions.append(f"**📍 From {chunk.document_name} (Page {chunk.page_number}):**\n{definition_text}.")
                                    term_found[term] = True
                                    break

                    # Stop if we found definitions for both terms
                    if len(term_found) >= 2:
                        break
                if len(term_found) >= 2:
                    break

            if definitions:
                return "\n\n".join(definitions[:2])

        # Handle list questions
        elif any(phrase in question_lower for phrase in ['list', 'types', 'kinds', 'categories']):
            # Look for the most comprehensive chunk that contains multiple types/items
            best_chunk = None
            max_types = 0

            for chunk in relevant_chunks:
                text = chunk.text
                # Count how many different types/items this chunk contains
                type_count = text.lower().count(':') + text.lower().count('listening')

                if type_count > max_types:
                    max_types = type_count
                    best_chunk = chunk

            if best_chunk:
                # Return the full chunk content for list questions
                return f"**📍 From {best_chunk.document_name} (Page {best_chunk.page_number}):**\n\n{best_chunk.text}"

        # Handle application/usage questions (When is X used?)
        elif any(phrase in question_lower for phrase in ['when is', 'when do', 'used', 'examples']):
            # Extract the term being asked about
            term = ""
            for word in question_lower.split():
                if word not in ['when', 'is', 'do', 'used', 'give', 'examples', 'of', 'important', '?']:
                    term = word
                    break

            # Find content about when/how this term is used
            for chunk in relevant_chunks:
                text = chunk.text
                sentences = text.split('.')

                for sentence in sentences:
                    sentence_clean = sentence.strip()
                    if (term.lower() in sentence_clean.lower() and
                        len(sentence_clean) > 20 and
                        any(usage_word in sentence_clean.lower() for usage_word in
                            ['when', 'used', 'often', 'common', 'situations', 'examples', 'done'])):
                        return f"**📍 From {chunk.document_name} (Page {chunk.page_number}):**\n\n{sentence_clean}."

        # Default: Find the most relevant content
        search_terms = question_lower.split()
        best_match = None
        best_score = 0

        for chunk in relevant_chunks:
            chunk_text_lower = chunk.text.lower()
            score = sum(1 for term in search_terms if term in chunk_text_lower)

            if score > best_score:
                best_score = score
                best_match = chunk

        if best_match:
            # Extract the most relevant sentences
            sentences = best_match.text.split('.')
            relevant_sentences = []

            for sentence in sentences:
                if any(term in sentence.lower() for term in search_terms):
                    relevant_sentences.append(sentence.strip())

            if relevant_sentences:
                content = '. '.join(relevant_sentences[:2]) + '.'
                return f"**📍 From {best_match.document_name} (Page {best_match.page_number}):**\n\n{content}"
            else:
                # Return first part of the chunk
                preview = best_match.text[:400] + "..." if len(best_match.text) > 400 else best_match.text
                return f"**📍 From {best_match.document_name} (Page {best_match.page_number}):**\n\n{preview}"

        # Final fallback
        top_chunk = relevant_chunks[0]
        preview = top_chunk.text[:400] + "..." if len(top_chunk.text) > 400 else top_chunk.text
        return f"**📄 From {top_chunk.document_name} (Page {top_chunk.page_number}):**\n\n{preview}"
    
    def generate_demo_answer(self, question: str, relevant_chunks: List[DocumentChunk]) -> str:
        """Generate demo answer when LLM is not available."""
        if not relevant_chunks:
            return f"""I don't have specific information about "{question}" in the uploaded documents. 

🤗 **Hugging Face Demo Mode**
To get AI-powered answers, please:
1. Install required packages: `pip install transformers torch`
2. Get free Hugging Face token: https://huggingface.co/settings/tokens
3. Update .env file with your token
4. Restart StudyMate"""
        
        # Create a simple answer from relevant chunks
        sources_text = "\n\n".join([
            f"**From {chunk.document_name} (Page {chunk.page_number}):**\n{chunk.text[:200]}..."
            for chunk in relevant_chunks[:2]
        ])
        
        return f"""**Demo Response for: "{question}"**

Based on your study materials, here are the most relevant sections:

{sources_text}

🤗 **This is Hugging Face demo mode.** For AI-generated answers:
1. Get free token: https://huggingface.co/settings/tokens
2. Update .env file: `HUGGINGFACE_API_TOKEN=your_token`
3. Restart StudyMate for full AI power!"""

def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="🎓 StudyMate AI - Intelligent Study Assistant",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for stunning design
    st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Styles */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        font-family: 'Poppins', sans-serif;
    }

    /* Header Styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 3rem 2rem;
        border-radius: 25px;
        margin-bottom: 2rem;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        text-align: center;
        animation: fadeInDown 1s ease-out;
        position: relative;
        overflow: hidden;
    }

    .main-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        pointer-events: none;
    }

    .main-header h1 {
        color: white;
        font-size: 4rem;
        font-weight: 800;
        margin: 0;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.4);
        letter-spacing: -2px;
        position: relative;
        z-index: 1;
    }

    .main-header .subtitle {
        color: rgba(255,255,255,0.95);
        font-size: 1.4rem;
        margin: 1rem 0;
        font-weight: 400;
        position: relative;
        z-index: 1;
    }

    .main-header .features {
        color: rgba(255,255,255,0.85);
        font-size: 1.1rem;
        margin: 1rem 0 0 0;
        font-weight: 300;
        position: relative;
        z-index: 1;
    }

    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
    }

    .sidebar-section {
        background: rgba(255,255,255,0.1);
        padding: 1.5rem;
        border-radius: 20px;
        margin: 1rem 0;
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255,0.2);
        transition: all 0.3s ease;
    }

    .sidebar-section:hover {
        background: rgba(255,255,255,0.15);
        transform: translateY(-2px);
    }

    /* Question Container */
    .question-container {
        background: rgba(255,255,255,0.98);
        padding: 2.5rem;
        border-radius: 25px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.15);
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.5);
        backdrop-filter: blur(10px);
    }

    /* Answer Container */
    .answer-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2.5rem;
        border-radius: 25px;
        margin: 2rem 0;
        box-shadow: 0 20px 60px rgba(0,0,0,0.25);
        animation: slideInUp 0.8s ease-out;
        position: relative;
        overflow: hidden;
    }

    .answer-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(45deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        pointer-events: none;
    }

    /* Source Cards */
    .source-card {
        background: rgba(255,255,255,0.15);
        padding: 2rem;
        border-radius: 20px;
        margin: 1.5rem 0;
        border-left: 5px solid #4facfe;
        backdrop-filter: blur(15px);
        transition: all 0.3s ease;
        cursor: pointer;
    }

    .source-card:hover {
        background: rgba(255,255,255,0.2);
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 15px 40px rgba(0,0,0,0.2);
    }

    /* Status Indicators */
    .status-success {
        background: linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-weight: 600;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        animation: pulse 2s infinite;
    }

    .status-info {
        background: linear-gradient(135deg, #3498db 0%, #74b9ff 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        font-weight: 600;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
    }

    /* Enhanced Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #ff6b6b 0%, #ffa500 100%);
        color: white;
        border: none;
        padding: 1rem 2.5rem;
        border-radius: 30px;
        font-weight: 600;
        font-size: 1.2rem;
        transition: all 0.3s ease;
        box-shadow: 0 10px 30px rgba(255, 107, 107, 0.4);
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 15px 40px rgba(255, 107, 107, 0.6);
        background: linear-gradient(135deg, #ff5252 0%, #ff9500 100%);
    }

    /* Animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }

    @keyframes glow {
        0% { box-shadow: 0 0 20px rgba(79, 172, 254, 0.5); }
        50% { box-shadow: 0 0 30px rgba(79, 172, 254, 0.8); }
        100% { box-shadow: 0 0 20px rgba(79, 172, 254, 0.5); }
    }

    /* File Upload Styling */
    .uploadedFile {
        background: rgba(255,255,255,0.15);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 5px solid #4facfe;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }

    .uploadedFile:hover {
        background: rgba(255,255,255,0.2);
        transform: translateX(5px);
    }

    /* Enhanced Text Areas */
    .stTextArea > div > div > textarea {
        border-radius: 20px;
        border: 3px solid #e0e0e0;
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        padding: 1.5rem;
        transition: all 0.3s ease;
        background: rgba(255,255,255,0.95);
        color: #333333 !important;
    }

    .stTextArea > div > div > textarea:focus {
        border-color: #4facfe;
        box-shadow: 0 0 20px rgba(79, 172, 254, 0.3);
        animation: glow 2s infinite;
        color: #333333 !important;
    }

    .stTextArea > div > div > textarea::placeholder {
        color: #666666 !important;
        opacity: 0.8;
    }

    /* Progress Bars */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 10px;
    }

    /* Hide Streamlit Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 12px;
    }

    ::-webkit-scrollbar-track {
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    /* Floating Elements */
    .floating {
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }
    </style>
    """, unsafe_allow_html=True)

    # Stunning Header
    st.markdown("""
    <div class="main-header floating">
        <h1>🎓 StudyMate AI</h1>
        <div class="subtitle">Intelligent Study Assistant Powered by Hugging Face</div>
        <div class="features">📚 Upload PDFs • 🤖 Ask Questions • ⚡ Get Instant AI Answers</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize StudyMate
    if 'studymate' not in st.session_state:
        st.session_state.studymate = HuggingFaceStudyMate()
    
    studymate = st.session_state.studymate
    
    # Enhanced Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-section">
            <h2 style="color: white; text-align: center; margin-bottom: 1rem;">
                📚 Document Library
            </h2>
        </div>
        """, unsafe_allow_html=True)

        # Upload section with enhanced styling
        st.markdown("""
        <div class="sidebar-section">
            <h3 style="color: white; margin-bottom: 1rem;">📤 Upload Files</h3>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Drag and drop your PDF files here",
            type=['pdf'],
            accept_multiple_files=True,
            help="📋 Upload your study materials (PDF format, max 200MB per file)"
        )

        st.markdown("</div>", unsafe_allow_html=True)

        # Display uploaded files
        if uploaded_files:
            st.markdown("""
            <div class="sidebar-section">
                <h4 style="color: white; margin-bottom: 1rem;">📄 Uploaded Files</h4>
            """, unsafe_allow_html=True)

            for file in uploaded_files:
                file_size = len(file.getvalue()) / (1024 * 1024)  # Size in MB
                st.markdown(f"""
                <div class="uploadedFile">
                    <strong>{file.name}</strong><br>
                    <small>{file_size:.1f} MB • PDF</small>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # Process button with enhanced styling
            if st.button("🚀 Process Documents", key="process_btn"):
                with st.spinner("🔄 Processing your documents..."):
                    studymate.chunks = []
                    progress_bar = st.progress(0)

                    for i, file in enumerate(uploaded_files):
                        progress_bar.progress((i + 1) / len(uploaded_files))
                        chunks = studymate.process_pdf(file)
                        studymate.chunks.extend(chunks)

                    if studymate.chunks:
                        studymate.build_vector_index()
                        st.markdown(f"""
                        <div class="status-success">
                            ✅ Successfully processed {len(studymate.chunks)} text chunks from {len(uploaded_files)} documents!
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.error("❌ No text could be extracted from the documents")

        # Enhanced Status Section
        st.markdown("""
        <div class="sidebar-section">
            <h3 style="color: white; margin-bottom: 1rem;">⚡ System Status</h3>
        """, unsafe_allow_html=True)

        if studymate.llm_pipeline:
            st.markdown("""
            <div class="status-success">
                🤗 Hugging Face AI Connected
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="status-info">
                🔧 Demo Mode Active<br>
                <small>Get HF token for full AI power</small>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="status-info" style="margin-top: 1rem;">
            📊 Documents: {len(studymate.chunks)} chunks loaded
        </div>
        """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # Additional Info Section
        st.markdown("""
        <div class="sidebar-section">
            <h4 style="color: white; margin-bottom: 1rem;">💡 Tips</h4>
            <ul style="color: rgba(255,255,255,0.8); font-size: 0.9rem;">
                <li>Upload clear, text-based PDFs</li>
                <li>Ask specific questions</li>
                <li>Use keywords from your documents</li>
                <li>Try different question formats</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Enhanced Main Content with Feature Cards
    st.markdown("""
    <div style="margin: 2rem 0;">
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem;">
            <div class="source-card floating" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; border-left: none;">
                <h3 style="margin: 0 0 1rem 0;">📚 Smart Document Processing</h3>
                <p style="margin: 0; opacity: 0.9;">Upload PDFs and our AI will intelligently extract and index your content for instant search and retrieval.</p>
            </div>
            <div class="source-card floating" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; border-left: none; animation-delay: 0.2s;">
                <h3 style="margin: 0 0 1rem 0;">🤖 AI-Powered Answers</h3>
                <p style="margin: 0; opacity: 0.9;">Ask questions in natural language and get precise answers extracted directly from your study materials.</p>
            </div>
            <div class="source-card floating" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); color: white; border-left: none; animation-delay: 0.4s;">
                <h3 style="margin: 0 0 1rem 0;">⚡ Instant Search</h3>
                <p style="margin: 0; opacity: 0.9;">Find specific information instantly with our advanced semantic search powered by Hugging Face embeddings.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Enhanced Question Interface
    st.markdown("""
    <div class="question-container">
        <h2 style="text-align: center; color: #333; margin-bottom: 2rem; font-weight: 600;">
            🎯 Ask Your Question
        </h2>
        <p style="text-align: center; color: #666; margin-bottom: 2rem; font-size: 1.1rem;">
            Type your question below and get instant, accurate answers from your uploaded documents
        </p>
    </div>
    """, unsafe_allow_html=True)

    question = st.text_area(
        "Your Question",
        placeholder="Type question here:",
        height=120,
        key="question_input",
        label_visibility="collapsed"
    )
    
    # Enhanced Answer Button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Get AI-Powered Answer", type="primary", key="answer_btn"):
            if not question.strip():
                st.markdown("""
                <div style="background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%); padding: 1.5rem; border-radius: 15px; text-align: center; color: #333;">
                    ⚠️ Please enter a question to get started!
                </div>
                """, unsafe_allow_html=True)
            elif not studymate.chunks:
                st.markdown("""
                <div style="background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%); padding: 1.5rem; border-radius: 15px; text-align: center; color: #333;">
                    📚 Please upload and process some documents first!
                </div>
                """, unsafe_allow_html=True)
            else:
                # Loading animation
                with st.spinner("🤗 AI is analyzing your documents and generating the perfect answer..."):
                    # Search for relevant chunks
                    relevant_chunks = studymate.search_relevant_chunks(question, top_k=8)

                    # Generate answer
                    answer = studymate.generate_answer(question, relevant_chunks)

                    # Enhanced Answer Display
                    st.markdown("""
                    <div class="answer-container">
                        <h2 style="margin: 0 0 1.5rem 0; text-align: center; position: relative; z-index: 1;">
                            🎯 AI Answer
                        </h2>
                        <div style="position: relative; z-index: 1; font-size: 1.1rem; line-height: 1.6;">
                    """, unsafe_allow_html=True)

                    st.markdown(answer)

                    st.markdown("</div></div>", unsafe_allow_html=True)

                    # Enhanced Sources Display
                    if relevant_chunks:
                        st.markdown("""
                        <div style="margin-top: 2rem;">
                            <h2 style="text-align: center; color: #333; margin-bottom: 2rem; font-weight: 600;">
                                📚 Source References
                            </h2>
                        </div>
                        """, unsafe_allow_html=True)

                        # Display sources in a beautiful grid
                        for i, chunk in enumerate(relevant_chunks[:3]):
                            st.markdown(f"""
                            <div class="source-card">
                                <h4 style="color: white; margin: 0 0 1rem 0;">
                                    📄 Source {i+1}: {chunk.document_name} (Page {chunk.page_number})
                                </h4>
                                <div style="background: rgba(255,255,255,0.1); padding: 1rem; border-radius: 10px; font-family: 'Inter', sans-serif; line-height: 1.5;">
                                    {chunk.text[:300]}{'...' if len(chunk.text) > 300 else ''}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                    # Success message
                    st.markdown("""
                    <div style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); padding: 1.5rem; border-radius: 15px; text-align: center; margin-top: 2rem; color: #333;">
                        ✨ Answer generated successfully! Ask another question to continue learning.
                    </div>
                    """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style="margin-top: 4rem; text-align: center; padding: 2rem; background: rgba(255,255,255,0.1); border-radius: 15px;">
        <h3 style="color: #333; margin-bottom: 1rem;">🎓 StudyMate AI</h3>
        <p style="color: #666; margin: 0;">Powered by Hugging Face • Built with Streamlit • Made with ❤️</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
