"""
Export Skill

Exports normalized metadata to target formats.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)


class ExportSkill:
    """
    Skill for exporting metadata to target formats.
    
    **Description**: Converts to target format (CSV/JSON/Database), generates
    data dictionary, and creates summary statistics.
    
    **Inputs**:
    - source: Source name
    - Normalized files from validate skill
    
    **Outputs**:
    - JSON exports in output directory
    - Data dictionary
    - Summary statistics
    """
    
    description = "Exports metadata to target formats (CSV/JSON/Database)"
    inputs = ["source"]
    outputs = ["json_exports", "data_dictionary", "summary"]
    
    def __init__(self, config_dir: Path, output_dir: Path):
        self.config_dir = Path(config_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.normalized_dir = config_dir.parent / "data" / "normalized"
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the export skill.
        
        Args:
            source: Name of the source
            
        Returns:
            Export results
        """
        logger.info(f"Exporting metadata for source: {source}")
        
        if source == "insee":
            return self._export_insee()
        else:
            raise ValueError(f"Export not implemented for source: {source}")
    
    def _export_insee(self) -> Dict[str, Any]:
        """Export INSEE metadata."""
        result = {
            "source": "insee",
            "files_exported": [],
            "exported_at": self._get_timestamp()
        }
        
        # Export series metadata to JSON
        series_input = self.normalized_dir / "series_metadata.csv"
        if series_input.exists():
            json_output = self.output_dir / "insee_series_metadata.json"
            self._csv_to_json(series_input, json_output)
            result["files_exported"].append(str(json_output))
            
            # Create data dictionary
            dict_output = self.output_dir / "insee_data_dictionary.json"
            self._create_data_dictionary(series_input, dict_output)
            result["files_exported"].append(str(dict_output))
        
        # Export dimensions to JSON
        dim_input = self.normalized_dir / "dimensions.csv"
        if dim_input.exists():
            dim_output = self.output_dir / "insee_dimensions.json"
            self._csv_to_json(dim_input, dim_output)
            result["files_exported"].append(str(dim_output))
        
        # Create summary statistics
        summary_output = self.output_dir / "insee_summary.json"
        self._create_summary(self.normalized_dir, summary_output)
        result["files_exported"].append(str(summary_output))
        
        logger.info(f"Exported {len(result['files_exported'])} files")
        
        return result
    
    def _csv_to_json(self, input_file: Path, output_file: Path):
        """Convert CSV to JSON."""
        data = []
        
        with open(input_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Remove empty values
                cleaned = {k: v for k, v in row.items() if v}
                data.append(cleaned)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Converted {len(data)} records to JSON: {output_file.name}")
    
    def _create_data_dictionary(self, series_file: Path, output_file: Path):
        """Create data dictionary from series file."""
        with open(series_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
        
        dictionary = {
            "description": "INSEE BDM Time Series Metadata",
            "fields": []
        }
        
        for header in headers:
            field_info = {
                "name": header,
                "type": "string",
                "description": self._get_field_description(header)
            }
            
            # Determine if dimension field
            if header.startswith('dim_'):
                field_info["category"] = "dimension"
                field_info["dimension"] = header.replace('dim_', '')
            elif header in ['idbank', 'dataflow']:
                field_info["category"] = "identifier"
            else:
                field_info["category"] = "attribute"
            
            dictionary["fields"].append(field_info)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(dictionary, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created data dictionary: {output_file.name}")
    
    def _get_field_description(self, field_name: str) -> str:
        """Get description for a field."""
        descriptions = {
            "idbank": "Unique identifier for the time series",
            "dataflow": "Thematic grouping (dataflow) the series belongs to",
            "dim_PERIODICITE": "Frequency (A=Annual, M=Monthly, Q=Quarterly)",
            "dim_INDICATEUR": "Indicator type code",
            "dim_ZONE_GEO": "Geographic area code",
            "dim_UNITE": "Measurement unit",
            "dim_CORRECTION": "Adjustment type (CVS-CJO=seasonally adjusted, BRUT=raw)"
        }
        return descriptions.get(field_name, f"Dimension: {field_name}")
    
    def _create_summary(self, normalized_dir: Path, output_file: Path):
        """Create summary statistics."""
        summary = {
            "generated_at": self._get_timestamp(),
            "source": "INSEE BDM",
            "statistics": {}
        }
        
        # Series statistics
        series_file = normalized_dir / "series_metadata.csv"
        if series_file.exists():
            with open(series_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            
            summary["statistics"]["total_series"] = len(rows)
            
            # Count by dataflow
            dataflows = {}
            for row in rows:
                df = row.get('dataflow', 'unknown')
                dataflows[df] = dataflows.get(df, 0) + 1
            
            summary["statistics"]["series_by_dataflow"] = dataflows
            summary["statistics"]["total_dataflows"] = len(dataflows)
        
        # Dimensions statistics
        dim_file = normalized_dir / "dimensions.csv"
        if dim_file.exists():
            with open(dim_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                dim_rows = list(reader)
            
            summary["statistics"]["total_dimension_values"] = len(dim_rows)
            
            # Count by dimension
            dims = {}
            for row in dim_rows:
                d = row.get('dimension_code', 'unknown')
                dims[d] = dims.get(d, 0) + 1
            
            summary["statistics"]["values_per_dimension"] = dims
            summary["statistics"]["total_dimensions"] = len(dims)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Created summary: {output_file.name}")
    
    def has_output(self, source: str) -> bool:
        """Check if exports already exist."""
        summary_file = self.output_dir / f"{source}_summary.json"
        return summary_file.exists()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()