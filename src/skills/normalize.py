"""
Normalize Skill

Transforms raw metadata into normalized structured format.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class NormalizeSkill:
    """
    Skill for normalizing extracted metadata.
    
    **Description**: Parses concatenated dimension strings, maps codes to labels
    using referential, flattens nested structures, and creates standardized output.
    
    **Inputs**:
    - source: Source name
    - Raw CSV files from extract skill
    
    **Outputs**:
    - series_metadata.csv: Flattened series data
    - dimensions.csv: Dimension reference
    """
    
    description = "Transforms raw metadata into normalized structured format"
    inputs = ["source"]
    outputs = ["series_metadata", "dimensions"]
    
    def __init__(self, config_dir: Path, data_dir: Path):
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
        self.output_dir = data_dir / "normalized"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Cache for dimension codes
        self._code_cache: Dict[str, Dict[str, Dict[str, str]]] = {}
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the normalize skill.
        
        Args:
            source: Name of the source
            
        Returns:
            Normalization results
        """
        logger.info(f"Normalizing metadata for source: {source}")
        
        if source == "insee":
            return self._normalize_insee()
        else:
            raise ValueError(f"Normalization not implemented for source: {source}")
    
    def _normalize_insee(self) -> Dict[str, Any]:
        """Normalize INSEE metadata."""
        result = {
            "source": "insee",
            "files_created": [],
            "normalized_at": self._get_timestamp()
        }
        
        # Load raw data files
        idbank_file = self.data_dir / "202603_correspondance_idbank_dimension.csv"
        variables_file = self.data_dir / "202603_liste_variables_modalites.csv"
        
        if not idbank_file.exists():
            raise FileNotFoundError(f"Raw file not found: {idbank_file}")
        
        # Load code-to-label mappings
        self._load_code_mappings(variables_file)
        
        # Normalize series data
        output_file = self.output_dir / "series_metadata.csv"
        stats = self._normalize_series_file(idbank_file, output_file)
        result["files_created"].append(str(output_file))
        result["series_count"] = stats["series_count"]
        result["dimensions_found"] = stats["dimensions"]
        
        # Normalize dimensions reference
        dim_output_file = self.output_dir / "dimensions.csv"
        self._create_dimensions_reference(variables_file, dim_output_file)
        result["files_created"].append(str(dim_output_file))
        
        logger.info(f"Normalized {stats['series_count']} series with {len(stats['dimensions'])} dimensions")
        
        return result
    
    def _load_code_mappings(self, variables_file: Path):
        """Load code-to-label mappings from variables file."""
        logger.info("Loading code mappings...")
        
        with open(variables_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            for row in reader:
                var_code = row.get('VAR_CODE', '')
                mod_code = row.get('MOD_CODE', '')
                mod_lib_fr = row.get('MOD_LIBFR', '')
                mod_lib_en = row.get('MOB_LIBEN', '')
                
                if var_code and mod_code:
                    if var_code not in self._code_cache:
                        self._code_cache[var_code] = {}
                    self._code_cache[var_code][mod_code] = {
                        'label_fr': mod_lib_fr,
                        'label_en': mod_lib_en
                    }
        
        logger.info(f"Loaded {len(self._code_cache)} dimension code tables")
    
    def _normalize_series_file(
        self,
        input_file: Path,
        output_file: Path
    ) -> Dict[str, Any]:
        """
        Normalize the series idbank-dimension mapping file.
        
        Parses: list_mod (dot-separated values) and list_var (dot-separated dimension names)
        """
        stats = {
            "series_count": 0,
            "dimensions": set()
        }
        
        with open(input_file, 'r', encoding='utf-8') as f_in, \
             open(output_file, 'w', encoding='utf-8', newline='') as f_out:
            
            reader = csv.DictReader(f_in, delimiter=';')
            
            # Determine max number of dimensions
            sample_rows = [next(reader) for _ in range(100)]
            f_in.seek(0)  # Reset file
            
            # Build output header
            fieldnames = ['idbank', 'dataflow']
            all_dimensions = set()
            for row in sample_rows:
                list_var = row.get('list_var', '')
                if list_var:
                    dims = list_var.split('.')
                    all_dimensions.update(dims)
            
            # Add dimension columns
            for dim in sorted(all_dimensions):
                fieldnames.append(f"dim_{dim}")
            
            writer = csv.DictWriter(f_out, fieldnames=fieldnames)
            writer.writeheader()
            
            # Process all rows
            reader = csv.DictReader(f_in, delimiter=';')
            for row in reader:
                famille = row.get('famille', '')
                idbank = row.get('idbank', '')
                list_mod = row.get('list_mod', '')
                list_var = row.get('list_var', '')
                
                # Parse dimension names
                dimensions = list_var.split('.') if list_var else []
                stats["dimensions"].update(dimensions)
                
                # Parse dimension values
                values = list_mod.split('.') if list_mod else []
                
                # Build normalized row
                output_row = {
                    'idbank': idbank,
                    'dataflow': famille
                }
                
                # Add each dimension as separate column
                for i, dim in enumerate(dimensions):
                    if i < len(values):
                        output_row[f"dim_{dim}"] = values[i]
                    else:
                        output_row[f"dim_{dim}"] = ""
                
                writer.writerow(output_row)
                stats["series_count"] += 1
        
        stats["dimensions"] = list(stats["dimensions"])
        
        return stats
    
    def _create_dimensions_reference(
        self,
        variables_file: Path,
        output_file: Path
    ):
        """Create a clean dimensions reference file."""
        dimensions = {}
        
        with open(variables_file, 'r', encoding='utf-8') as f_in:
            reader = csv.DictReader(f_in, delimiter=';')
            for row in reader:
                var_code = row.get('VAR_CODE', '')
                var_lib_fr = row.get('VAR_LIBFR', '')
                var_lib_en = row.get('VAR_LIBEN', '')
                mod_code = row.get('MOD_CODE', '')
                mod_lib_fr = row.get('MOD_LIBFR', '')
                mod_lib_en = row.get('MOB_LIBEN', '')
                
                if var_code:
                    if var_code not in dimensions:
                        dimensions[var_code] = {
                            'code': var_code,
                            'label_fr': var_lib_fr,
                            'label_en': var_lib_en,
                            'values': []
                        }
                    
                    dimensions[var_code]['values'].append({
                        'code': mod_code,
                        'label_fr': mod_lib_fr,
                        'label_en': mod_lib_en
                    })
        
        # Write output
        with open(output_file, 'w', encoding='utf-8', newline='') as f_out:
            writer = csv.DictWriter(f_out, fieldnames=[
                'dimension_code', 'dimension_label_fr', 'dimension_label_en',
                'value_code', 'value_label_fr', 'value_label_en'
            ])
            writer.writeheader()
            
            for dim_code, dim_data in sorted(dimensions.items()):
                for val in dim_data['values']:
                    writer.writerow({
                        'dimension_code': dim_code,
                        'dimension_label_fr': dim_data['label_fr'],
                        'dimension_label_en': dim_data['label_en'],
                        'value_code': val['code'],
                        'value_label_fr': val['label_fr'],
                        'value_label_en': val['label_en']
                    })
        
        logger.info(f"Created dimensions reference with {len(dimensions)} dimensions")
    
    def has_output(self, source: str) -> bool:
        """Check if normalized files already exist."""
        series_file = self.output_dir / "series_metadata.csv"
        dim_file = self.output_dir / "dimensions.csv"
        return series_file.exists() and dim_file.exists()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()