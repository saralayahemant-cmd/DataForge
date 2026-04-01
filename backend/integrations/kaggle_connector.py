"""Kaggle dataset integration connector."""

import os
import tempfile
import zipfile
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class KaggleConnector:
    """Handle Kaggle dataset downloads and imports."""

    def __init__(self):
        """Initialize Kaggle connector with API credentials from environment."""
        self.username = os.getenv("KAGGLE_USERNAME")
        self.api_key = os.getenv("KAGGLE_KEY")

        if not self.username or not self.api_key:
            raise ValueError(
                "KAGGLE_USERNAME and KAGGLE_KEY environment variables must be set"
            )

        # Initialize Kaggle API
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi
            self.api = KaggleApi()
            self.api.authenticate()
        except ImportError:
            raise ImportError(
                "kaggle package not found. Install with: pip install kaggle"
            )

    def download_dataset(
        self, dataset_id: str, extract_path: Optional[str] = None
    ) -> Path:
        """
        Download dataset from Kaggle.

        Args:
            dataset_id: Kaggle dataset ID (e.g., 'username/dataset-name')
            extract_path: Optional path to extract files to. Defaults to temp directory.

        Returns:
            Path to extracted dataset directory
        """
        if not extract_path:
            extract_path = tempfile.mkdtemp(prefix="kaggle_dataset_")

        extract_path = Path(extract_path)
        extract_path.mkdir(parents=True, exist_ok=True)

        try:
            logger.info(f"Downloading Kaggle dataset: {dataset_id}")
            self.api.dataset_download_files(
                dataset=dataset_id, path=str(extract_path), unzip=True
            )
            logger.info(f"Dataset downloaded to: {extract_path}")
            return extract_path
        except Exception as e:
            logger.error(f"Failed to download dataset {dataset_id}: {str(e)}")
            raise

    def get_first_csv(self, dataset_path: Path) -> Optional[Path]:
        """
        Find and return the first CSV file in the dataset.

        Args:
            dataset_path: Path to the extracted dataset directory

        Returns:
            Path to the first CSV file or None if no CSV found
        """
        csv_files = list(dataset_path.glob("**/*.csv"))
        if csv_files:
            logger.info(f"Found {len(csv_files)} CSV files, using: {csv_files[0]}")
            return csv_files[0]
        logger.warning(f"No CSV files found in {dataset_path}")
        return None

    def import_dataset(self, dataset_id: str) -> Optional[Path]:
        """
        Import Kaggle dataset and return path to first CSV.

        Args:
            dataset_id: Kaggle dataset ID (e.g., 'username/dataset-name')

        Returns:
            Path to first CSV file or None if no CSV found
        """
        try:
            dataset_path = self.download_dataset(dataset_id)
            csv_path = self.get_first_csv(dataset_path)
            return csv_path
        except Exception as e:
            logger.error(f"Dataset import failed: {str(e)}")
            raise
