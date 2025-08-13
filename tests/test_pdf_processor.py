"""
Tests for PDF processing functionality.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, patch
import sys

# Add src to path
sys.path.append('src')

from studymate.core.pdf_processor import PDFProcessor, DocumentChunk


class TestPDFProcessor:
    """Test cases for PDFProcessor class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = PDFProcessor(chunk_size=100, overlap_size=20)
    
    def test_initialization(self):
        """Test PDFProcessor initialization."""
        assert self.processor.chunk_size == 100
        assert self.processor.overlap_size == 20
    
    def test_clean_text(self):
        """Test text cleaning functionality."""
        # Test excessive whitespace removal
        dirty_text = "This  is   a    test\n\n\n\nwith   extra   spaces"
        cleaned = self.processor._clean_text(dirty_text)
        expected = "This is a test\n\nwith extra spaces"
        assert cleaned == expected
        
        # Test page number removal
        text_with_page_nums = "Content here\n123\nMore content"
        cleaned = self.processor._clean_text(text_with_page_nums)
        assert "123" not in cleaned
    
    def test_chunk_documents_short_page(self):
        """Test chunking when page is shorter than chunk size."""
        pages = [{
            'page_number': 1,
            'text': 'Short text content',
            'source_file': 'test.pdf'
        }]
        
        chunks = self.processor.chunk_documents(pages)
        
        assert len(chunks) == 1
        assert chunks[0].text == 'Short text content'
        assert chunks[0].page_number == 1
        assert chunks[0].chunk_index == 0
    
    def test_chunk_documents_long_page(self):
        """Test chunking when page is longer than chunk size."""
        # Create text longer than chunk_size (100 words)
        long_text = ' '.join([f'word{i}' for i in range(150)])
        
        pages = [{
            'page_number': 1,
            'text': long_text,
            'source_file': 'test.pdf'
        }]
        
        chunks = self.processor.chunk_documents(pages)
        
        # Should create multiple chunks
        assert len(chunks) > 1
        
        # Check overlap
        first_chunk_words = chunks[0].text.split()
        second_chunk_words = chunks[1].text.split()
        
        # Should have overlap_size words in common
        overlap_words = first_chunk_words[-self.processor.overlap_size:]
        second_start_words = second_chunk_words[:self.processor.overlap_size]
        
        assert overlap_words == second_start_words
    
    def test_document_chunk_dataclass(self):
        """Test DocumentChunk dataclass."""
        chunk = DocumentChunk(
            text="Test content",
            page_number=1,
            chunk_index=0,
            source_file="test.pdf",
            metadata={'word_count': 2}
        )
        
        assert chunk.text == "Test content"
        assert chunk.page_number == 1
        assert chunk.chunk_index == 0
        assert chunk.source_file == "test.pdf"
        assert chunk.metadata['word_count'] == 2
    
    @patch('fitz.open')
    def test_extract_text_from_pdf_success(self, mock_fitz_open):
        """Test successful PDF text extraction."""
        # Mock PyMuPDF objects
        mock_page = Mock()
        mock_page.get_text.return_value = "Sample PDF content"
        
        mock_doc = Mock()
        mock_doc.__len__.return_value = 1
        mock_doc.load_page.return_value = mock_page
        mock_doc.close.return_value = None
        
        mock_fitz_open.return_value = mock_doc
        
        # Test extraction
        result = self.processor.extract_text_from_pdf("test.pdf")
        
        assert len(result) == 1
        assert result[0]['page_number'] == 1
        assert result[0]['text'] == "Sample PDF content"
        assert result[0]['source_file'] == "test.pdf"
        
        mock_fitz_open.assert_called_once_with("test.pdf")
        mock_doc.close.assert_called_once()
    
    @patch('fitz.open')
    def test_extract_text_from_pdf_error(self, mock_fitz_open):
        """Test PDF extraction error handling."""
        mock_fitz_open.side_effect = Exception("File not found")
        
        with pytest.raises(Exception, match="File not found"):
            self.processor.extract_text_from_pdf("nonexistent.pdf")
    
    @patch.object(PDFProcessor, 'extract_text_from_pdf')
    def test_process_pdf(self, mock_extract):
        """Test complete PDF processing pipeline."""
        # Mock extracted pages
        mock_pages = [{
            'page_number': 1,
            'text': 'Test content for processing',
            'source_file': 'test.pdf'
        }]
        mock_extract.return_value = mock_pages
        
        # Process PDF
        chunks = self.processor.process_pdf("test.pdf")
        
        assert len(chunks) == 1
        assert isinstance(chunks[0], DocumentChunk)
        assert chunks[0].text == 'Test content for processing'
        mock_extract.assert_called_once_with("test.pdf")
    
    @patch.object(PDFProcessor, 'process_pdf')
    def test_process_multiple_pdfs(self, mock_process_pdf):
        """Test processing multiple PDF files."""
        # Mock individual PDF processing
        mock_chunks = [
            DocumentChunk("Content 1", 1, 0, "file1.pdf"),
            DocumentChunk("Content 2", 1, 1, "file2.pdf")
        ]
        mock_process_pdf.side_effect = [
            [mock_chunks[0]],  # First PDF returns 1 chunk
            [mock_chunks[1]]   # Second PDF returns 1 chunk
        ]
        
        pdf_paths = ["file1.pdf", "file2.pdf"]
        all_chunks = self.processor.process_multiple_pdfs(pdf_paths)
        
        assert len(all_chunks) == 2
        assert all_chunks[0].source_file == "file1.pdf"
        assert all_chunks[1].source_file == "file2.pdf"
        assert mock_process_pdf.call_count == 2
    
    @patch.object(PDFProcessor, 'process_pdf')
    def test_process_multiple_pdfs_with_error(self, mock_process_pdf):
        """Test processing multiple PDFs with one failing."""
        # First PDF succeeds, second fails
        mock_chunk = DocumentChunk("Content 1", 1, 0, "file1.pdf")
        mock_process_pdf.side_effect = [
            [mock_chunk],  # First PDF succeeds
            Exception("Processing error")  # Second PDF fails
        ]
        
        pdf_paths = ["file1.pdf", "file2.pdf"]
        all_chunks = self.processor.process_multiple_pdfs(pdf_paths)
        
        # Should return chunks from successful PDF only
        assert len(all_chunks) == 1
        assert all_chunks[0].source_file == "file1.pdf"
