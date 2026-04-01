"""Google Sheets and CSV URL integration connector."""

import re
import tempfile
from pathlib import Path
from typing import Optional
import logging
import requests

logger = logging.getLogger(__name__)


class GoogleSheetsConnector:
    """Handle Google Sheets and CSV URL imports."""

    @staticmethod
    def extract_sheet_id(url: str) -> Optional[str]:
        """
        Extract Google Sheets ID from various URL formats.

        Args:
            url: Google Sheets URL

        Returns:
            Sheet ID or None if not a valid Google Sheets URL
        """
        # Match patterns like /spreadsheets/d/{id}/ or /d/{id}
        match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
        if match:
            return match.group(1)

        # Try direct ID match
        match = re.search(r"(?:id=)([a-zA-Z0-9-_]+)", url)
        if match:
            return match.group(1)

        return None

    @staticmethod
    def build_export_url(sheet_id: str, gid: Optional[str] = None) -> str:
        """
        Build Google Sheets export URL for CSV.

        Args:
            sheet_id: Google Sheets ID
            gid: Optional specific sheet GID (default: 0 for first sheet)

        Returns:
            Export URL for CSV download
        """
        gid = gid or "0"
        return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"

    @staticmethod
    def download_csv(url: str, save_path: Optional[str] = None) -> Path:
        """
        Download CSV from URL (Google Sheets export or direct CSV).

        Args:
            url: Direct CSV URL or Google Sheets URL
            save_path: Optional path to save CSV. Defaults to temp directory.

        Returns:
            Path to downloaded CSV file
        """
        csv_path = Path(save_path or tempfile.mktemp(suffix=".csv"))

        try:
            logger.info(f"Downloading CSV from: {url}")
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            csv_path.write_bytes(response.content)
            logger.info(f"CSV saved to: {csv_path}")
            return csv_path
        except Exception as e:
            logger.error(f"Failed to download CSV: {str(e)}")
            raise

    def import_sheets(self, url: str) -> Path:
        """
        Import data from Google Sheets.

        Args:
            url: Google Sheets sharing URL

        Returns:
            Path to downloaded CSV file
        """
        sheet_id = self.extract_sheet_id(url)
        if not sheet_id:
            raise ValueError(f"Invalid Google Sheets URL: {url}")

        export_url = self.build_export_url(sheet_id)
        return self.download_csv(export_url)

    def import_csv(self, url: str) -> Path:
        """
        Import data from direct CSV URL.

        Args:
            url: Direct URL to CSV file (GitHub raw, data.gov, etc.)

        Returns:
            Path to downloaded CSV file
        """
        # Validate it's a likely CSV URL
        if not (url.endswith(".csv") or "csv" in url.lower()):
            logger.warning(f"URL doesn't appear to be CSV: {url}")

        return self.download_csv(url)

    def import_data(self, url: str) -> Path:
        """
        Intelligently import data from URL (auto-detects format).

        Args:
            url: Google Sheets URL or direct CSV URL

        Returns:
            Path to downloaded CSV file
        """
        if "google" in url.lower() and "sheets" in url.lower():
            logger.info("Detected Google Sheets URL")
            return self.import_sheets(url)
        else:
            logger.info("Treating as direct CSV URL")
            return self.import_csv(url)
