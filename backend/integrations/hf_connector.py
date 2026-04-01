"""HuggingFace Datasets integration connector."""

import tempfile
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class HuggingFaceConnector:
    """Handle HuggingFace Datasets loading and conversion."""

    def __init__(self):
        """Initialize HuggingFace connector."""
        try:
            from datasets import load_dataset
            self.load_dataset = load_dataset
        except ImportError:
            raise ImportError(
                "huggingface_hub package not found. Install with: pip install datasets"
            )

    def load_dataset_to_csv(
        self,
        dataset_name: str,
        split: str = "train",
        max_rows: Optional[int] = None,
        save_path: Optional[str] = None,
    ) -> Path:
        """
        Load HuggingFace dataset and convert to CSV.

        Args:
            dataset_name: HuggingFace dataset name (e.g., 'imdb', 'glue')
            split: Dataset split to load (default: 'train')
            max_rows: Optional max number of rows to load (for large datasets)
            save_path: Optional path to save CSV. Defaults to temp directory.

        Returns:
            Path to saved CSV file
        """
        csv_path = Path(save_path or tempfile.mktemp(suffix=".csv"))

        try:
            logger.info(f"Loading HuggingFace dataset: {dataset_name}/{split}")
            dataset = self.load_dataset(dataset_name, split=split, streaming=False)

            # Limit rows if specified
            if max_rows and len(dataset) > max_rows:
                logger.info(f"Limiting dataset to {max_rows} rows")
                dataset = dataset.select(range(max_rows))

            # Convert to pandas DataFrame and save as CSV
            df = dataset.to_pandas()
            df.to_csv(csv_path, index=False)

            logger.info(f"Dataset saved to CSV: {csv_path}")
            logger.info(f"Dataset shape: {df.shape}")
            return csv_path

        except Exception as e:
            logger.error(f"Failed to load dataset {dataset_name}: {str(e)}")
            raise

    def get_available_splits(self, dataset_name: str) -> list:
        """
        Get available splits for a HuggingFace dataset.

        Args:
            dataset_name: HuggingFace dataset name

        Returns:
            List of available split names
        """
        try:
            from datasets import get_dataset_config_names
            logger.info(f"Fetching available splits for {dataset_name}")
            splits = get_dataset_config_names(dataset_name)
            return splits if splits else ["train", "test", "validation"]
        except Exception as e:
            logger.error(f"Failed to get splits for {dataset_name}: {str(e)}")
            return ["train", "test", "validation"]

    def import_dataset(
        self,
        dataset_name: str,
        split: str = "train",
        max_rows: Optional[int] = None,
    ) -> Path:
        """
        Import HuggingFace dataset as CSV.

        Args:
            dataset_name: HuggingFace dataset name
            split: Dataset split to load
            max_rows: Optional max rows to load

        Returns:
            Path to CSV file
        """
        return self.load_dataset_to_csv(
            dataset_name=dataset_name,
            split=split,
            max_rows=max_rows,
        )
