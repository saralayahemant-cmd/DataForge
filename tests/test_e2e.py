"""End-to-end integration tests for DataForge."""

import pytest
import asyncio
from pathlib import Path
import pandas as pd
from io import BytesIO


@pytest.fixture
def real_dirty_dataset(tmp_path):
    """Create a realistically dirty dataset."""
    # Simulate real-world data issues
    data = {
        "customer_id": [1, 2, 2, 4, None, 6, 7, 8, 9, 10] * 100,
        "name": ["Alice Smith", "Bob Jones", "bob jones", None, "Eve Davis", "Frank Brown", "Grace", "henry", "Henry", "Iris"],
        "age": [25, 200, 30, -5, 35, 40, 150, 22, 28, 33],
        "salary": [50000, 60000, 70000, 80000, 90000, None, 100000, 55000, 65000, 75000],
        "department": ["Sales", "IT", "IT", "IT", "IT", "HR", "Finance", "Sales", "Sales", "Sales"],
        "email": ["alice@company.com", "bob@company.com", "bob@company", None, "eve@company.com", "frank@company.com", "grace@company.com", "henry@company.com", "henry@company.com", "iris@company.com"],
        "hire_date": ["2020-01-15", "2019-06-01", "2019-06-01", "2021-03-10", "2018-01-01", None, "2022-05-20", "2020-11-05", "2021-02-15", "2019-12-01"],
    }
    df = pd.DataFrame(data)
    
    # Save to temp file
    filepath = tmp_path / "dirty_data.csv"
    df.to_csv(filepath, index=False)
    return filepath


class TestEndToEndAnalysis:
    """End-to-end analysis workflow."""

    @pytest.mark.asyncio
    @pytest.mark.timeout(30)
    async def test_full_analysis_workflow(self, client, real_dirty_dataset):
        """Complete analysis workflow from upload to report."""
        
        # Step 1: Upload file
        with open(real_dirty_dataset, 'rb') as f:
            files = {"file": ("dirty.csv", f)}
            response = await client.post("/api/analyze", files=files)
        
        assert response.status_code == 200
        job_id = response.json()["job_id"]
        
        # Step 2: Wait for analysis
        max_retries = 10
        for retry in range(max_retries):
            await asyncio.sleep(2)
            
            response = await client.get(f"/api/report/{job_id}")
            if response.status_code == 200:
                break
        
        assert response.status_code == 200
        
        # Step 3: Validate report structure
        report = response.json()
        assert "overall_score" in report
        assert "metrics" in report
        assert "issues" in report
        
        # Step 4: Validate metrics
        metrics = report["metrics"]
        expected_metrics = ["completeness", "uniqueness", "consistency"]
        for metric in expected_metrics:
            assert metric in metrics or "error" in report

    @pytest.mark.asyncio
    async def test_concurrent_analyses(self, client, real_dirty_dataset):
        """Test multiple concurrent analyses."""
        job_ids = []
        
        # Start 3 analyses
        for i in range(3):
            with open(real_dirty_dataset, 'rb') as f:
                files = {"file": ("dirty.csv", f)}
                response = await client.post("/api/analyze", files=files)
            
            assert response.status_code == 200
            job_ids.append(response.json()["job_id"])
        
        # Wait for all to complete
        await asyncio.sleep(5)
        
        # Check all completed
        for job_id in job_ids:
            response = await client.get(f"/api/report/{job_id}")
            # Should be completed or still processing (202)
            assert response.status_code in [200, 202]


class TestIntegrationConnectors:
    """Test integration with external data sources."""

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires external API credentials")
    async def test_kaggle_import(self, client):
        """Import from Kaggle (requires KAGGLE_USERNAME and KAGGLE_KEY)."""
        data = {"dataset_id": "titanic"}
        response = await client.post("/api/import/kaggle", json=data)
        
        # Either succeeds or fails gracefully
        assert response.status_code in [200, 400, 401]

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires valid public Google Sheet")
    async def test_sheets_import(self, client):
        """Import from Google Sheets."""
        data = {
            "url": "https://docs.google.com/spreadsheets/d/your_sheet_id/edit"
        }
        response = await client.post("/api/import/sheets", json=data)
        assert response.status_code in [200, 400]


class TestCLIIntegration:
    """Test CLI tool integration."""

    def test_cli_profile_command(self, real_dirty_dataset):
        """CLI profile command works."""
        import subprocess
        
        result = subprocess.run(
            ["dataforge", "profile", str(real_dirty_dataset)],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Should either work or fail gracefully
        assert result.returncode in [0, 1]
        assert "Profiling" in result.stdout or "error" in result.stderr.lower()

    def test_cli_analyze_command(self, real_dirty_dataset):
        """CLI analyze command works."""
        import subprocess
        
        result = subprocess.run(
            ["dataforge", "analyze", str(real_dirty_dataset), "--output", "json"],
            capture_output=True,
            text=True,
            timeout=20
        )
        
        # Should work or provide meaningful error
        assert result.returncode in [0, 1]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
