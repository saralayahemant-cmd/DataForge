"""PyTest Configuration for Backend Tests"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

import pytest


@pytest.fixture
async def client():
    """FastAPI test client."""
    from fastapi.testclient import TestClient
    # Import from actual app (you'll implement main.py)
    # from main import app
    
    # For now, return mock
    class MockClient:
        async def get(self, path):
            return MockResponse(404, {})
        async def post(self, path, **kwargs):
            return MockResponse(404, {})
    
    return MockClient()


class MockResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data
    
    def json(self):
        return self._data


# Test configuration
pytest_plugins = ['pytest_asyncio']

# Markers for test categorization
def pytest_configure(config):
    config.addinivalue_line(
        "markers", "asyncio: mark test as async"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
