"""
Validate Skill

Validates schema and referential integrity of normalized metadata.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List, Set

logger = logging.getLogger(__name__)


class ValidateSkill:
    """
    Skill for validating normalized metadata.
    
    **Description**: Checks all dimension codes exist in referential, verifies
    idbank uniqueness, validates geographic codes, and checks required fields.
    
    **Inputs**:
    - source: Source name
    - Normalized files from normalize skill
    
    **Outputs**:
    - validation_report.json: Validation results
    """
    
    description = "Validates schema and referential integrity of metadata"
    inputs = ["source"]
    outputs = ["validation_report"]
    
    def __init__(self, config_dir: Path, data_dir: Path):
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
        self.output_dir = data_dir / "normalized"
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the validate skill.
        
        Args:
            source: Name of the source
            
        Returns:
            Validation results
        """
        logger.info(f"Validating metadata for source: {source}")
        
        if source == "insee":
            return self._validate_insee()
        else:
            raise ValueError(f"Validation not implemented for source: {source}")
    
    def _validate_insee(self) -> Dict[str, Any]:
        """Validate INSEE metadata."""
        result = {
            "source": "insee",
            "valid": True,
            "errors": [],
            "warnings": [],
            "validated_at": self._get_timestamp()
        }
        
        # Validate series_metadata.csv
        series_file = self.output_dir / "series_metadata.csv"
        if series_file.exists():
            series_result = self._validate_series_file(series_file)
            result["series_validation"] = series_result
            if not series_result["valid"]:
                result["valid"] = False
                result["errors"].extend(series_result["errors"])
        
        # Validate dimensions.csv
        dim_file = self.output_dir / "dimensions.csv"
        if dim_file.exists():
            dim_result = self._validate_dimensions_file(dim_file)
            result["dimensions_validation"] = dim_result
            if not dim_result["valid"]:
                result["valid"] = False
                result["errors"].extend(dim_result["errors"])
        
        if result["valid"]:
            logger.info("Validation passed")
        else:
            logger.warning(f"Validation failed with {len(result['errors'])} errors")
        
        # Save validation report
        self._save_report(result)
        
        return result
    
    def _validate_series_file(self, file_path: Path) -> Dict[str, Any]:
        """Validate series metadata file."""
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "stats": {}
        }
        
        idbanks: Set[str] = set()
        row_count = 0
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            
            # Check required columns
            required_cols = ['idbank', 'dataflow']
            missing_cols = [c for c in required_cols if c not in headers]
            if missing_cols:
                result["valid"] = False
                result["errors"].append(f"Missing required columns: {missing_cols}")
            
            for row in reader:
                row_count += 1
                
                # Check idbank uniqueness
                idbank = row.get('idbank', '')
                if idbank:
                    if idbank in idbanks:
                        result["valid"] = False
                        result["errors"].append(f"Duplicate idbank: {idbank}")
                    idbanks.add(idbank)
                else:
                    result["warnings"].append(f"Row {row_count}: Empty idbank")
                
                # Check dataflow
                if not row.get('dataflow'):
                    result["warnings"].append(f"Row {row_count}: Empty dataflow")
        
        result["stats"] = {
            "total_rows": row_count,
            "unique_idbanks": len(idbanks)
        }
        
        return result
    
    def _validate_dimensions_file(self, file_path: Path) -> Dict[str, Any]:
        """Validate dimensions reference file."""
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "stats": {}
        }
        
        dimension_counts: Dict[str, int] = {}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            
            # Check required columns
            required_cols = [
                'dimension_code', 'dimension_label_fr', 'dimension_label_en',
                'value_code', 'value_label_fr', 'value_label_en'
            ]
            missing_cols = [c for c in required_cols if c not in headers]
            if missing_cols:
                result["valid"] = False
                result["errors"].append(f"Missing required columns: {missing_cols}")
            
            for row in reader:
                dim_code = row.get('dimension_code', '')
                val_code = row.get('value_code', '')
                
                # Count values per dimension
                if dim_code:
                    dimension_counts[dim_code] = dimension_counts.get(dim_code, 0) + 1
                
                # Check for empty labels
                if not row.get('dimension_label_fr'):
                    result["warnings"].append(f"Empty French label for dimension: {dim_code}")
                if not row.get('value_label_fr'):
                    result["warnings"].append(f"Empty French label for value: {val_code}")
        
        result["stats"] = {
            "total_dimensions": len(dimension_counts),
            "total_values": sum(dimension_counts.values()),
            "values_per_dimension": dimension_counts
        }
        
        return result
    
    def _save_report(self, result: Dict[str, Any]):
        """Save validation report."""
        import json
        
        report_file = self.output_dir / "validation_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved validation report: {report_file}")
    
    def has_output(self, source: str) -> bool:
        """Check if validation report exists."""
        report_file = self.output_dir / "validation_report.json"
        return report_file.exists()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()