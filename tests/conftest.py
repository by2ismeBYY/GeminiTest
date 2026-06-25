import pytest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@pytest.fixture
def mock_streamlit():
    """Mock streamlit module for testing"""
    import streamlit as st
    return st
