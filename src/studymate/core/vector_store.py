"""
Vector Store Module for StudyMate

Handles semantic embeddings and FAISS-based similarity search for efficient
retrieval of relevant document chunks.
"""

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Dict, Optional
import pickle
import os
import logging
from .pdf_processor import DocumentChunk

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Manages document embeddings and semantic search using SentenceTransformers + FAISS.
    
    Features:
    - High-quality embeddings using SentenceTransformers
    - Fast similarity search with FAISS indexing
    - Persistent storage for embeddings and metadata
    - Optimized for academic content retrieval
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", index_path: str = None):
        """
        Initialize vector store.
        
        Args:
            model_name: SentenceTransformers model for embeddings
            index_path: Path to save/load FAISS index and metadata
        """
        self.model_name = model_name
        self.index_path = index_path
        self.model = None
        self.index = None
        self.chunks = []
        self.embeddings = None
        
        # Load model
        self._load_model()
        
        # Load existing index if available
        if index_path and os.path.exists(f"{index_path}.faiss"):
            self.load_index()
    
    def _load_model(self):
        """Load SentenceTransformers model."""
        try:
            self.model = SentenceTransformer(self.model_name)
            logger.info(f"Loaded SentenceTransformer model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load model {self.model_name}: {str(e)}")
            raise
    
    def add_documents(self, chunks: List[DocumentChunk]):
        """
        Add document chunks to the vector store.
        
        Args:
            chunks: List of DocumentChunk objects to index
        """
        if not chunks:
            logger.warning("No chunks provided to add_documents")
            return
        
        logger.info(f"Adding {len(chunks)} chunks to vector store")
        
        # Extract text for embedding
        texts = [chunk.text for chunk in chunks]
        
        # Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        
        # Store chunks and embeddings
        self.chunks.extend(chunks)
        
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
        
        # Build/rebuild FAISS index
        self._build_index()
        
        logger.info(f"Vector store now contains {len(self.chunks)} chunks")
    
    def _build_index(self):
        """Build FAISS index from embeddings."""
        if self.embeddings is None or len(self.embeddings) == 0:
            logger.warning("No embeddings available to build index")
            return
        
        # Use L2 distance for similarity search
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        
        # Add embeddings to index
        self.index.add(self.embeddings.astype('float32'))
        
        logger.info(f"Built FAISS index with {self.index.ntotal} vectors")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[DocumentChunk, float]]:
        """
        Search for most relevant chunks based on query.
        
        Args:
            query: Search query text
            top_k: Number of top results to return
            
        Returns:
            List of tuples (DocumentChunk, similarity_score)
        """
        if self.index is None or len(self.chunks) == 0:
            logger.warning("Vector store is empty or index not built")
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])
        
        # Search in FAISS index
        distances, indices = self.index.search(
            query_embedding.astype('float32'), 
            min(top_k, len(self.chunks))
        )
        
        # Convert distances to similarity scores (lower distance = higher similarity)
        # Using negative distance as similarity score
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.chunks):  # Valid index
                similarity_score = 1.0 / (1.0 + distance)  # Convert to similarity
                results.append((self.chunks[idx], similarity_score))
        
        logger.info(f"Found {len(results)} relevant chunks for query")
        return results
    
    def save_index(self, path: str = None):
        """
        Save FAISS index and metadata to disk.
        
        Args:
            path: Base path for saving (without extension)
        """
        if path is None:
            path = self.index_path
        
        if path is None:
            logger.warning("No path specified for saving index")
            return
        
        try:
            # Save FAISS index
            if self.index is not None:
                faiss.write_index(self.index, f"{path}.faiss")
            
            # Save metadata (chunks and embeddings)
            metadata = {
                'chunks': self.chunks,
                'embeddings': self.embeddings,
                'model_name': self.model_name
            }
            
            with open(f"{path}.pkl", 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info(f"Saved vector store to {path}")
            
        except Exception as e:
            logger.error(f"Failed to save index: {str(e)}")
            raise
    
    def load_index(self, path: str = None):
        """
        Load FAISS index and metadata from disk.
        
        Args:
            path: Base path for loading (without extension)
        """
        if path is None:
            path = self.index_path
        
        if path is None:
            logger.warning("No path specified for loading index")
            return
        
        try:
            # Load FAISS index
            if os.path.exists(f"{path}.faiss"):
                self.index = faiss.read_index(f"{path}.faiss")
            
            # Load metadata
            if os.path.exists(f"{path}.pkl"):
                with open(f"{path}.pkl", 'rb') as f:
                    metadata = pickle.load(f)
                
                self.chunks = metadata.get('chunks', [])
                self.embeddings = metadata.get('embeddings', None)
                
                # Verify model compatibility
                saved_model = metadata.get('model_name', '')
                if saved_model != self.model_name:
                    logger.warning(f"Model mismatch: saved={saved_model}, current={self.model_name}")
            
            logger.info(f"Loaded vector store from {path} with {len(self.chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Failed to load index: {str(e)}")
            raise
    
    def clear(self):
        """Clear all stored data."""
        self.chunks = []
        self.embeddings = None
        self.index = None
        logger.info("Cleared vector store")
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store."""
        return {
            'total_chunks': len(self.chunks),
            'model_name': self.model_name,
            'index_size': self.index.ntotal if self.index else 0,
            'embedding_dimension': self.embeddings.shape[1] if self.embeddings is not None else 0
        }
