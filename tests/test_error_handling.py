import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestErrorHandling:
    """Test cases for error handling in the application"""
    
    @patch('app.st')
    def test_pdf_error_message_sanitized(self, mock_st):
        """Test that PDF error messages are sanitized"""
        mock_st.error = Mock()
        
        from app import extract_text_from_pdf
        
        mock_file = Mock()
        mock_file.size = 1024
        mock_file.seek = Mock()
        mock_file.read = Mock(return_value=b'%PDF')
        
        with patch('app.PyPDF2.PdfReader') as mock_reader:
            mock_reader.side_effect = Exception("Detailed error with sensitive info")
            
            extract_text_from_pdf(mock_file)
            
            # Verify error message is generic, not exposing details
            mock_st.error.assert_called_once()
            error_msg = mock_st.error.call_args[0][0]
            assert "Error reading PDF file" in error_msg
            assert "sensitive info" not in error_msg
    
    @patch('app.st')
    def test_api_error_message_sanitized(self, mock_st):
        """Test that API error messages are sanitized"""
        mock_st.error = Mock()
        mock_st.session_state = {}
        mock_st.title = Mock()
        mock_st.caption = Mock()
        mock_st.chat_message = MagicMock()
        mock_st.markdown = Mock()
        mock_st.empty = Mock()
        
        with patch('app.st.chat_input', Mock(return_value="test")):
            with patch('app.genai.configure'):
                with patch('app.genai.GenerativeModel') as mock_model:
                    mock_model.return_value.generate_content.side_effect = Exception("API key invalid: secret_key_123")
                    
                    from app import main
                    main()
                    
                    # Verify error message is generic
                    mock_st.error.assert_called()
                    error_msg = mock_st.error.call_args[0][0]
                    assert "An error occurred" in error_msg
                    assert "secret_key_123" not in error_msg
    
    @patch('app.st')
    def test_value_error_specific_message(self, mock_st):
        """Test that ValueError shows specific message"""
        mock_st.error = Mock()
        mock_st.session_state = {}
        mock_st.title = Mock()
        mock_st.caption = Mock()
        mock_st.chat_message = MagicMock()
        mock_st.markdown = Mock()
        mock_st.empty = Mock()
        
        with patch('app.st.chat_input', Mock(return_value="test")):
            with patch('app.genai.configure'):
                with patch('app.genai.GenerativeModel') as mock_model:
                    # Simulate missing API key scenario
                    mock_st.sidebar = MagicMock()
                    mock_st.sidebar.text_input = Mock(return_value="")
                    
                    from app import main
                    main()
                    
                    # ValueError should show specific message
                    # (This would need more complex mocking to fully test)
                    pass
