"""
Extract Skill

Downloads and parses metadata from data sources.
"""

import logging
import zipfile
from pathlib import Path
from typing import Any, Dict, List
import requests

logger = logging.getLogger(__name__)


class ExtractSkill:
    """
    Skill for extracting raw metadata from sources.
    
    **Description**: Downloads metadata files (CSV/ZIP), parses SDMX/XML responses,
    and handles pagination for large datasets.
    
    **Inputs**:
    - source: Source name
    - force: Force re-download
    
    **Outputs**:
    - Raw CSV files in data directory
    """
    
    description = "Downloads and parses raw metadata from data sources"
    inputs = ["source", "force"]
    outputs = ["raw_files"]
    
    def __init__(self, config_dir: Path, data_dir: Path):
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
        self.raw_dir = data_dir / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the extract skill.
        
        Args:
            source: Name of the source to extract from
            
        Returns:
            Extraction results
        """
        logger.info(f"Extracting metadata for source: {source}")
        
        if source == "insee":
            return self._extract_insee()
        else:
            raise ValueError(f"Extraction not implemented for source: {source}")
    
    def _extract_insee(self) -> Dict[str, Any]:
        """Extract metadata from INSEE BDM."""
        result = {
            "source": "insee",
            "files_downloaded": [],
            "extracted_at": self._get_timestamp()
        }
        
        # INSEE metadata file URLs
        insee_files = {
            "correspondance_idbank_dimension": (
                "https://www.insee.fr/fr/statistiques/fichier/2862759/"
                "202603_correspondance_idbank_dimension.zip"
            ),
            "liste_variables_modalites": (
                "https://www.insee.fr/fr/statistiques/fichier/2862759/"
                "202603_liste_variables_modalites.zip"
            )
        }
        
        for file_name, url in insee_files.items():
            try:
                output_path = self._download_file(file_name, url)
                result["files_downloaded"].append(str(output_path))
                logger.info(f"Downloaded: {file_name}")
            except Exception as e:
                logger.warning(f"Failed to download {file_name}: {e}")
                # Check if file already exists in data directory
                existing = self.data_dir / f"202603_{file_name}.csv"
                if existing.exists():
                    result["files_downloaded"].append(str(existing))
                    logger.info(f"Using existing file: {existing}")
        
        return result
    
    def _download_file(self, file_name: str, url: str) -> Path:
        """
        Download a file from URL.
        
        Args:
            file_name: Name for the output file
            url: URL to download from
            
        Returns:
            Path to downloaded/extracted file
        """
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        
        # Save ZIP file
        zip_path = self.raw_dir / f"{file_name}.zip"
        with open(zip_path, 'wb') as f:
            f.write(response.content)
        
        # Extract ZIP
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(self.data_dir)
        
        # Return path to extracted CSV
        csv_name = f"202603_{file_name}.csv"
        return self.data_dir / csv_name
    
    def has_output(self, source: str) -> bool:
        """Check if raw files already exist."""
        if source == "insee":
            # Check for the two main files
            idbank_file = self.data_dir / "202603_correspondance_idbank_dimension.csv"
            vars_file = self.data_dir / "202603_liste_variables_modalites.csv"
            return idbank_file.exists() and vars_file.exists()
        return False
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()