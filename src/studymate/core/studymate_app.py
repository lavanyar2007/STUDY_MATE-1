"""
StudyMate Application Core

Main application class that orchestrates PDF processing, vector search,
and LLM-based answer generation for academic Q&A.
"""

import os
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

from .pdf_processor import PDFProcessor, DocumentChunk
from .vector_store import VectorStore
from .llm_client import WatsonxLLMClient, LLMResponse

logger = logging.getLogger(__name__)


@dataclass
class StudyMateConfig:
    """Configuration for StudyMate application."""
    # PDF Processing
    chunk_size: int = 500
    overlap_size: int = 100
    
    # Vector Store
    embedding_model: str = "all-MiniLM-L6-v2"
    index_path: str = "data/vector_index"
    
    # LLM
    watsonx_model: str = "ibm/granite-13b-chat-v2"
    max_tokens: int = 500
    temperature: float = 0.3
    
    # Search
    top_k_chunks: int = 5


class StudyMateApp:
    """
    Main StudyMate application class.
    
    Provides a complete pipeline for:
    1. PDF upload and processing
    2. Semantic search and retrieval
    3. Grounded answer generation
    4. Source verification and citation
    """
    
    def __init__(self, config: StudyMateConfig = None):
        """
        Initialize StudyMate application.
        
        Args:
            config: Application configuration
        """
        self.config = config or StudyMateConfig()
        
        # Initialize components
        self.pdf_processor = PDFProcessor(
            chunk_size=self.config.chunk_size,
            overlap_size=self.config.overlap_size
        )
        
        self.vector_store = VectorStore(
            model_name=self.config.embedding_model,
            index_path=self.config.index_path
        )
        
        self.llm_client = WatsonxLLMClient(
            model_id=self.config.watsonx_model
        )
        
        # Track loaded documents
        self.loaded_documents = []
        
        logger.info("StudyMate application initialized")
    
    def upload_documents(self, pdf_paths: List[str]) -> Dict:
        """
        Upload and process PDF documents.
        
        Args:
            pdf_paths: List of paths to PDF files
            
        Returns:
            Processing results and statistics
        """
        logger.info(f"Processing {len(pdf_paths)} PDF documents")
        
        try:
            # Process PDFs
            all_chunks = self.pdf_processor.process_multiple_pdfs(pdf_paths)
            
            if not all_chunks:
                return {
                    'success': False,
                    'message': 'No content could be extracted from the provided PDFs',
                    'stats': {}
                }
            
            # Add to vector store
            self.vector_store.add_documents(all_chunks)
            
            # Save index for persistence
            os.makedirs(os.path.dirname(self.config.index_path), exist_ok=True)
            self.vector_store.save_index()
            
            # Update loaded documents list
            self.loaded_documents.extend(pdf_paths)
            
            # Generate statistics
            stats = {
                'total_documents': len(pdf_paths),
                'total_chunks': len(all_chunks),
                'vector_store_stats': self.vector_store.get_stats()
            }
            
            logger.info(f"Successfully processed {len(pdf_paths)} documents")
            
            return {
                'success': True,
                'message': f'Successfully processed {len(pdf_paths)} documents',
                'stats': stats
            }
            
        except Exception as e:
            logger.error(f"Error processing documents: {str(e)}")
            return {
                'success': False,
                'message': f'Error processing documents: {str(e)}',
                'stats': {}
            }
    
    def ask_question(self, question: str) -> Dict:
        """
        Ask a question and get an answer based on uploaded documents.
        
        Args:
            question: User's question
            
        Returns:
            Answer with sources and metadata
        """
        if not self.loaded_documents:
            return {
                'success': False,
                'answer': 'No documents have been uploaded yet. Please upload PDF documents first.',
                'sources': [],
                'confidence': 0.0
            }
        
        try:
            logger.info(f"Processing question: {question[:100]}...")
            
            # Search for relevant chunks
            search_results = self.vector_store.search(
                query=question,
                top_k=self.config.top_k_chunks
            )
            
            if not search_results:
                return {
                    'success': True,
                    'answer': 'I could not find relevant information in the uploaded documents to answer your question.',
                    'sources': [],
                    'confidence': 0.0
                }
            
            # Extract chunks and similarity scores
            relevant_chunks = [chunk for chunk, score in search_results]
            similarity_scores = [score for chunk, score in search_results]
            
            # Generate answer using LLM
            llm_response = self.llm_client.generate_answer(
                question=question,
                context_chunks=relevant_chunks,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            # Prepare source information
            sources = []
            for i, (chunk, sim_score) in enumerate(search_results):
                sources.append({
                    'chunk_index': i + 1,
                    'text': chunk.text,
                    'page_number': chunk.page_number,
                    'source_file': os.path.basename(chunk.source_file),
                    'similarity_score': sim_score,
                    'word_count': len(chunk.text.split())
                })
            
            return {
                'success': True,
                'answer': llm_response.answer,
                'sources': sources,
                'confidence': llm_response.confidence,
                'model_used': llm_response.model_used
            }
            
        except Exception as e:
            logger.error(f"Error processing question: {str(e)}")
            return {
                'success': False,
                'answer': f'An error occurred while processing your question: {str(e)}',
                'sources': [],
                'confidence': 0.0
            }
    
    def get_document_stats(self) -> Dict:
        """Get statistics about loaded documents."""
        return {
            'loaded_documents': len(self.loaded_documents),
            'document_names': [os.path.basename(path) for path in self.loaded_documents],
            'vector_store_stats': self.vector_store.get_stats()
        }
    
    def clear_documents(self):
        """Clear all loaded documents and reset the application."""
        self.vector_store.clear()
        self.loaded_documents = []
        
        # Remove saved index files
        try:
            if os.path.exists(f"{self.config.index_path}.faiss"):
                os.remove(f"{self.config.index_path}.faiss")
            if os.path.exists(f"{self.config.index_path}.pkl"):
                os.remove(f"{self.config.index_path}.pkl")
        except Exception as e:
            logger.warning(f"Could not remove index files: {str(e)}")
        
        logger.info("Cleared all documents and reset application")
    
    def health_check(self) -> Dict:
        """Check the health status of all components."""
        status = {
            'pdf_processor': True,
            'vector_store': True,
            'llm_client': False,
            'overall': False
        }
        
        try:
            # Check LLM client
            if self.llm_client.model is not None:
                status['llm_client'] = True
        except Exception as e:
            logger.warning(f"LLM client health check failed: {str(e)}")
        
        status['overall'] = all(status.values())
        
        return {
            'status': status,
            'loaded_documents': len(self.loaded_documents),
            'vector_store_size': len(self.vector_store.chunks)
        }
