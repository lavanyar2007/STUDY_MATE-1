"""
PDF Processing Module for StudyMate

Handles PDF text extraction and preprocessing using PyMuPDF with optimized
chunking strategies for academic content.
"""

import fitz  # PyMuPDF
import re
from typing import List, Dict, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Represents a chunk of text from a PDF document."""
    text: str
    page_number: int
    chunk_index: int
    source_file: str
    metadata: Dict = None


class PDFProcessor:
    """
    Handles PDF text extraction and chunking for academic documents.
    
    Features:
    - High-quality text extraction using PyMuPDF
    - Intelligent chunking with overlap for context retention
    - Academic content optimization (preserves equations, references)
    - Metadata preservation for source tracking
    """
    
    def __init__(self, chunk_size: int = 500, overlap_size: int = 100):
        """
        Initialize PDF processor.
        
        Args:
            chunk_size: Target number of words per chunk
            overlap_size: Number of words to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        
    def extract_text_from_pdf(self, pdf_path: str) -> List[Dict]:
        """
        Extract text from PDF file page by page.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing page text and metadata
        """
        try:
            doc = fitz.open(pdf_path)
            pages = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Clean and preprocess text
                cleaned_text = self._clean_text(text)
                
                if cleaned_text.strip():  # Only add non-empty pages
                    pages.append({
                        'page_number': page_num + 1,
                        'text': cleaned_text,
                        'source_file': pdf_path
                    })
            
            doc.close()
            logger.info(f"Extracted text from {len(pages)} pages in {pdf_path}")
            return pages
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            raise
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and preprocess extracted text.
        
        Args:
            text: Raw text from PDF
            
        Returns:
            Cleaned text suitable for processing
        """
        # Remove excessive whitespace while preserving paragraph breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Remove page headers/footers (common patterns)
        text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Preserve mathematical expressions and references
        # (Keep patterns like "Equation 1", "Figure 2", "[1]", etc.)
        
        return text.strip()
    
    def chunk_documents(self, pages: List[Dict]) -> List[DocumentChunk]:
        """
        Split document pages into overlapping chunks.
        
        Args:
            pages: List of page dictionaries from extract_text_from_pdf
            
        Returns:
            List of DocumentChunk objects
        """
        chunks = []
        chunk_index = 0
        
        for page in pages:
            page_text = page['text']
            words = page_text.split()
            
            # If page is shorter than chunk size, treat as single chunk
            if len(words) <= self.chunk_size:
                chunks.append(DocumentChunk(
                    text=page_text,
                    page_number=page['page_number'],
                    chunk_index=chunk_index,
                    source_file=page['source_file'],
                    metadata={'word_count': len(words)}
                ))
                chunk_index += 1
            else:
                # Split into overlapping chunks
                start = 0
                while start < len(words):
                    end = min(start + self.chunk_size, len(words))
                    chunk_words = words[start:end]
                    chunk_text = ' '.join(chunk_words)
                    
                    chunks.append(DocumentChunk(
                        text=chunk_text,
                        page_number=page['page_number'],
                        chunk_index=chunk_index,
                        source_file=page['source_file'],
                        metadata={'word_count': len(chunk_words)}
                    ))
                    
                    chunk_index += 1
                    
                    # Move start position with overlap
                    if end >= len(words):
                        break
                    start = end - self.overlap_size
        
        logger.info(f"Created {len(chunks)} chunks from {len(pages)} pages")
        return chunks
    
    def process_pdf(self, pdf_path: str) -> List[DocumentChunk]:
        """
        Complete PDF processing pipeline.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of processed document chunks
        """
        pages = self.extract_text_from_pdf(pdf_path)
        chunks = self.chunk_documents(pages)
        return chunks
    
    def process_multiple_pdfs(self, pdf_paths: List[str]) -> List[DocumentChunk]:
        """
        Process multiple PDF files.
        
        Args:
            pdf_paths: List of PDF file paths
            
        Returns:
            Combined list of document chunks from all PDFs
        """
        all_chunks = []
        
        for pdf_path in pdf_paths:
            try:
                chunks = self.process_pdf(pdf_path)
                all_chunks.extend(chunks)
                logger.info(f"Processed {pdf_path}: {len(chunks)} chunks")
            except Exception as e:
                logger.error(f"Failed to process {pdf_path}: {str(e)}")
                continue
        
        logger.info(f"Total chunks from {len(pdf_paths)} PDFs: {len(all_chunks)}")
        return all_chunks
