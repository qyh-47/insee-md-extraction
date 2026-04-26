"""
Code Mapper Utility

Maps dimension codes to their French/English labels.
"""

import csv
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class CodeMapper:
    """
    Utility for mapping dimension codes to labels.
    
    Provides:
    - Code to French label lookup
    - Code to English label lookup
    - Dimension metadata
    """
    
    def __init__(self, variables_file: Optional[Path] = None):
        self.mappings: Dict[str, Dict[str, Dict[str, str]]] = {}
        self.dimension_info: Dict[str, Dict[str, str]] = {}
        
        if variables_file and variables_file.exists():
            self.load_from_file(variables_file)
    
    def load_from_file(self, file_path: Path):
        """
        Load code mappings from INSEE variables file.
        
        Args:
            file_path: Path to liste_variables_modalites.csv
        """
        logger.info(f"Loading code mappings from: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f, delimiter=';')
            
            for row in reader:
                var_code = row.get('VAR_CODE', '')
                var_lib_fr = row.get('VAR_LIBFR', '')
                var_lib_en = row.get('VAR_LIBEN', '')
                mod_code = row.get('MOD_CODE', '')
                mod_lib_fr = row.get('MOD_LIBFR', '')
                mod_lib_en = row.get('MOB_LIBEN', '')
                
                if not var_code or not mod_code:
                    continue
                
                # Store dimension info
                if var_code not in self.dimension_info:
                    self.dimension_info[var_code] = {
                        'label_fr': var_lib_fr,
                        'label_en': var_lib_en
                    }
                
                # Store code mappings
                if var_code not in self.mappings:
                    self.mappings[var_code] = {}
                
                self.mappings[var_code][mod_code] = {
                    'label_fr': mod_lib_fr,
                    'label_en': mod_lib_en
                }
        
        logger.info(
            f"Loaded {len(self.mappings)} dimensions with "
            f"{sum(len(v) for v in self.mappings.values())} total values"
        )
    
    def get_label(
        self,
        dimension: str,
        code: str,
        language: str = 'fr'
    ) -> Optional[str]:
        """
        Get label for a dimension code.
        
        Args:
            dimension: Dimension code (e.g., 'ZONE_GEO')
            code: Value code (e.g., 'FE')
            language: 'fr' or 'en'
            
        Returns:
            Label string or None if not found
        """
        if dimension not in self.mappings:
            return None
        
        if code not in self.mappings[dimension]:
            return None
        
        label_key = f'label_{language}'
        return self.mappings[dimension][code].get(label_key)
    
    def get_dimension_label(self, dimension: str, language: str = 'fr') -> Optional[str]:
        """
        Get the label for a dimension itself.
        
        Args:
            dimension: Dimension code
            language: 'fr' or 'en'
            
        Returns:
            Dimension label or None
        """
        if dimension not in self.dimension_info:
            return None
        
        label_key = f'label_{language}'
        return self.dimension_info[dimension].get(label_key)
    
    def get_all_codes(self, dimension: str) -> List[str]:
        """
        Get all codes for a dimension.
        
        Args:
            dimension: Dimension code
            
        Returns:
            List of code strings
        """
        if dimension not in self.mappings:
            return []
        
        return list(self.mappings[dimension].keys())
    
    def get_dimensions(self) -> List[str]:
        """
        Get list of all available dimensions.
        
        Returns:
            List of dimension codes
        """
        return list(self.mappings.keys())
    
    def search_codes(
        self,
        dimension: str,
        query: str,
        language: str = 'fr'
    ) -> List[Dict[str, str]]:
        """
        Search for codes matching a query.
        
        Args:
            dimension: Dimension to search in
            query: Search query (partial match)
            language: 'fr' or 'en'
            
        Returns:
            List of matching code-label pairs
        """
        if dimension not in self.mappings:
            return []
        
        query_lower = query.lower()
        label_key = f'label_{language}'
        
        results = []
        for code, labels in self.mappings[dimension].items():
            label = labels.get(label_key, '')
            if query_lower in label.lower() or query_lower in code.lower():
                results.append({
                    'code': code,
                    'label': label
                })
        
        return results
    
    def export_as_dict(self) -> Dict[str, Any]:
        """
        Export all mappings as a dictionary.
        
        Returns:
            Complete mappings dictionary
        """
        return {
            'dimensions': self.dimension_info,
            'mappings': self.mappings
        }
    
    def validate_code(self, dimension: str, code: str) -> bool:
        """
        Check if a code is valid for a dimension.
        
        Args:
            dimension: Dimension code
            code: Value code to validate
            
        Returns:
            True if valid, False otherwise
        """
        return dimension in self.mappings and code in self.mappings[dimension]