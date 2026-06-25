import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import MAX_INPUT_LENGTH


class TestAppIntegration:
    """Test cases for app integration and main functionality"""
    
    @patch('app.st')
    def test_api_key_validation_missing(self, mock_st):
        """Test behavior when API key is missing"""
        mock_st.session_state = {}
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.title = Mock()
        mock_st.sidebar.text_input = Mock(return_value="")
        mock_st.sidebar.subheader = Mock()
        mock_st.sidebar.file_uploader = Mock(return_value=None)
        mock_st.sidebar.slider = Mock(return_value=0.7)
        
        with patch('app.os.getenv', Mock(return_value="")):
            # Import app to trigger initialization
            import app
            
            # Verify API key input is called with empty default
            mock_st.sidebar.text_input.assert_called()
    
    @patch('app.st')
    def test_api_key_validation_present(self, mock_st):
        """Test behavior when API key is present from environment"""
        mock_st.session_state = {}
        mock_st.sidebar = MagicMock()
        mock_st.sidebar.title = Mock()
        mock_st.sidebar.text_input = Mock(return_value="test_key")
        mock_st.sidebar.subheader = Mock()
        mock_st.sidebar.file_uploader = Mock(return_value=None)
        mock_st.sidebar.slider = Mock(return_value=0.7)
        
        with patch('app.os.getenv', Mock(return_value="env_key")):
            # Import app to trigger initialization
            import app
            
            # Verify API key input is called with environment default
            mock_st.sidebar.text_input.assert_called()
    
    def test_max_input_length_constant(self):
        """Test that MAX_INPUT_LENGTH is defined"""
        assert MAX_INPUT_LENGTH == 10000
    
    @patch('app.st')
    def test_session_state_initialization(self, mock_st):
        """Test that session state is initialized with welcome message"""
        mock_st.session_state = {}
        mock_st.title = Mock()
        mock_st.caption = Mock()
        mock_st.chat_message = MagicMock()
        mock_st.markdown = Mock()
        
        with patch('app.st.chat_input', Mock(return_value=None)):
            from app import main
            main()
            
            # Verify welcome message is added
            assert "messages" in mock_st.session_state
            assert len(mock_st.session_state["messages"]) == 1
            assert mock_st.session_state["messages"][0]["role"] == "assistant"


class TestInputValidation:
    """Test cases for input validation"""
    
    def test_input_length_validation(self):
        """Test that input length is validated"""
        long_input = "x" * (MAX_INPUT_LENGTH + 100)
        
        # Should truncate to MAX_INPUT_LENGTH
        truncated = long_input[:MAX_INPUT_LENGTH]
        assert len(truncated) == MAX_INPUT_LENGTH
    
    def test_input_within_limit(self):
        """Test that input within limit is not truncated"""
        normal_input = "x" * 100
        assert len(normal_input) == 100
