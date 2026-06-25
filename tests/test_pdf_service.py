import pytest
import io
from unittest.mock import Mock, patch
import PyPDF2

# Import the function to test
from app import extract_text_from_pdf, MAX_FILE_SIZE


class TestExtractTextFromPDF:
    """Test cases for PDF text extraction function"""
    
    def test_extract_text_from_valid_pdf(self):
        """Test successful text extraction from valid PDF"""
        # Create a mock file object
        mock_file = Mock()
        mock_file.size = 1024  # 1KB, under limit
        mock_file.seek = Mock()
        mock_file.read = Mock(return_value=b'%PDF')
        
        # Mock PyPDF2.PdfReader
        with patch('app.PyPDF2.PdfReader') as mock_reader:
            mock_pdf = Mock()
            mock_page = Mock()
            mock_page.extract_text = Mock(return_value="Test content")
            mock_pdf.pages = [mock_page]
            mock_reader.return_value = mock_pdf
            
            result = extract_text_from_pdf(mock_file)
            
            assert result == "Test content"
    
    def test_extract_text_from_large_file(self):
        """Test error handling for file exceeding size limit"""
        mock_file = Mock()
        mock_file.size = MAX_FILE_SIZE + 1  # Exceeds limit
        
        with patch('streamlit.error') as mock_error:
            result = extract_text_from_pdf(mock_file)
            
            assert result == ""
            mock_error.assert_called_once()
    
    def test_extract_text_from_invalid_pdf_format(self):
        """Test error handling for invalid PDF file format"""
        mock_file = Mock()
        mock_file.size = 1024
        mock_file.seek = Mock()
        mock_file.read = Mock(return_value=b'NOT PDF')  # Invalid magic bytes
        
        with patch('streamlit.error') as mock_error:
            result = extract_text_from_pdf(mock_file)
            
            assert result == ""
            mock_error.assert_called_once()
    
    def test_extract_text_from_corrupted_pdf(self):
        """Test error handling for corrupted PDF"""
        mock_file = Mock()
        mock_file.size = 1024
        mock_file.seek = Mock()
        mock_file.read = Mock(return_value=b'%PDF')
        
        with patch('app.PyPDF2.PdfReader') as mock_reader:
            mock_reader.side_effect = Exception("Corrupted PDF")
            
            with patch('streamlit.error') as mock_error:
                result = extract_text_from_pdf(mock_file)
                
                assert result == ""
                mock_error.assert_called_once()
    
    def test_extract_text_from_empty_pdf(self):
        """Test handling of PDF with no pages"""
        mock_file = Mock()
        mock_file.size = 1024
        mock_file.seek = Mock()
        mock_file.read = Mock(return_value=b'%PDF')
        
        with patch('app.PyPDF2.PdfReader') as mock_reader:
            mock_pdf = Mock()
            mock_pdf.pages = []  # No pages
            mock_reader.return_value = mock_pdf
            
            result = extract_text_from_pdf(mock_file)
            
            assert result == ""
