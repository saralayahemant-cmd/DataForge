"""Backend API tests for DataForge."""

import pytest
from pathlib import Path
import pandas as pd
from io import BytesIO


@pytest.fixture
def sample_csv():
    """Create sample CSV data for testing."""
    data = {
        "age": [25, 30, 35, 40, 45],
        "salary": [50000, 60000, 70000, 80000, 90000],
        "department": ["Sales", "IT", "HR", "Sales", "IT"],
    }
    df = pd.DataFrame(data)
    
    # Convert to bytes
    buffer = BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer


@pytest.fixture
def dirty_csv():
    """Create CSV with known quality issues."""
    data = {
        "id": [1, 2, 2, 4, None, 6],  # Duplicate and missing
        "name": ["Alice", "bob", "Bob", None, "Eve", "Frank"],  # Formatting inconsistency
        "age": [25, 200, 30, -5, 35, 40],  # Outliers
        "gender": ["F", "M", "M", "M", "F", "M"],  # Class imbalance
    }
    df = pd.DataFrame(data)
    
    buffer = BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)
    return buffer


class TestHealthCheck:
    """Test health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, client):
        """Health check endpoint should return OK."""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["ok", "degraded"]


class TestAnalysisAPI:
    """Test analysis endpoints."""

    @pytest.mark.asyncio
    async def test_analyze_upload(self, client, sample_csv):
        """Upload CSV and start analysis."""
        files = {"file": ("test.csv", sample_csv)}
        response = await client.post("/api/analyze", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert len(data["job_id"]) > 0

    @pytest.mark.asyncio
    async def test_analyze_with_options(self, client, sample_csv):
        """Analysis with optional parameters."""
        files = {"file": ("test.csv", sample_csv)}
        data = {
            "target_column": "salary",
            "sensitive_columns": "department",
        }
        response = await client.post("/api/analyze", files=files, data=data)
        
        assert response.status_code == 200
        result = response.json()
        assert "job_id" in result

    @pytest.mark.asyncio
    async def test_get_report(self, client, sample_csv):
        """Retrieve completed report."""
        # Start analysis
        files = {"file": ("test.csv", sample_csv)}
        response = await client.post("/api/analyze", files=files)
        job_id = response.json()["job_id"]
        
        # Wait a bit for processing
        import asyncio
        await asyncio.sleep(2)
        
        # Get report
        response = await client.get(f"/api/report/{job_id}")
        assert response.status_code in [200, 202]  # 202 if still processing


class TestImportIntegrations:
    """Test external import endpoints."""

    @pytest.mark.asyncio
    async def test_import_csv_url(self, client):
        """Import from direct CSV URL."""
        data = {
            "url": "https://example.com/data.csv"
        }
        # This would fail without actual URL, so we test the endpoint exists
        response = await client.post("/api/import/csv", json=data)
        assert response.status_code in [200, 400]  # 400 for invalid URL is OK

    @pytest.mark.asyncio
    async def test_import_sheets(self, client):
        """Import from Google Sheets."""
        data = {
            "url": "https://docs.google.com/spreadsheets/d/fake_id/edit"
        }
        response = await client.post("/api/import/sheets", json=data)
        assert response.status_code in [200, 400]


class TestFileValidation:
    """Test file validation."""

    @pytest.mark.asyncio
    async def test_reject_non_csv(self, client):
        """Non-CSV files should be rejected."""
        file_content = b"This is not CSV content"
        files = {"file": ("test.txt", BytesIO(file_content))}
        response = await client.post("/api/analyze", files=files)
        
        # Should reject or handle gracefully
        assert response.status_code != 200 or "error" in response.json()

    @pytest.mark.asyncio
    async def test_file_size_limit(self, client):
        """Files exceeding size limit should be rejected."""
        # Create a large file (100MB)
        huge_data = "a," * 10000000
        huge_file = BytesIO(huge_data.encode())
        
        files = {"file": ("huge.csv", huge_file)}
        response = await client.post("/api/analyze", files=files)
        
        # Should reject due to size
        assert response.status_code == 413 or "error" in response.json()


class TestBiasDetection:
    """Test bias detection functionality."""

    @pytest.mark.asyncio
    async def test_detect_class_imbalance(self, client, dirty_csv):
        """Detect class imbalance in categorical columns."""
        files = {"file": ("dirty.csv", dirty_csv)}
        data = {"sensitive_columns": "gender"}
        response = await client.post("/api/analyze", files=files, data=data)
        
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # Get report (wait for completion)
        import asyncio
        await asyncio.sleep(2)
        
        response = await client.get(f"/api/report/{job_id}")
        if response.status_code == 200:
            report = response.json()
            # Should detect imbalance in gender column
            assert any("gender" in str(issue) for issue in report.get("issues", []))


class TestErrorHandling:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_missing_file(self, client):
        """Missing file should return error."""
        response = await client.post("/api/analyze", files={})
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_invalid_job_id(self, client):
        """Get report with invalid job ID."""
        response = await client.get("/api/report/invalid-id-12345")
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
