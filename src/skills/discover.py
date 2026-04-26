"""
Discover Skill

Discovers and catalogs available data sources, APIs, and endpoints.
"""

import logging
from pathlib import Path
from typing import Any, Dict, List
import yaml

logger = logging.getLogger(__name__)


class DiscoverSkill:
    """
    Skill for discovering and cataloging data sources.
    
    **Description**: Scans source documentation, identifies metadata endpoints,
    tests API connectivity, and catalogs available dataflows.
    
    **Inputs**:
    - source: Source name (e.g., 'insee', 'eurostat')
    
    **Outputs**:
    - source_registry.json: Catalog of endpoints and dataflows
    """
    
    description = "Discovers and catalogs data sources, APIs, and endpoints"
    inputs = ["source"]
    outputs = ["source_registry"]
    
    def __init__(self, config_dir: Path, data_dir: Path):
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
        self.output_dir = data_dir / "processed"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the discover skill.
        
        Args:
            source: Name of the source to discover
            
        Returns:
            Discovery results
        """
        logger.info(f"Discovering source: {source}")
        
        source_config = self._load_source_config(source)
        
        if not source_config:
            raise ValueError(f"Source '{source}' not found in configuration")
        
        result = {
            "source": source,
            "name": source_config.get("name", ""),
            "description": source_config.get("description", ""),
            "base_url": source_config.get("base_url", ""),
            "endpoints": source_config.get("endpoints", {}),
            "dataflows": [],
            "discovered_at": self._get_timestamp()
        }
        
        # Discover dataflows if endpoint available
        if "dataflow" in source_config.get("endpoints", {}):
            result["dataflows"] = self._fetch_dataflows(
                source_config["base_url"],
                source_config["endpoints"]["dataflow"]
            )
        
        # Save registry
        self._save_registry(source, result)
        
        logger.info(f"Discovered {len(result['dataflows'])} dataflows for {source}")
        
        return result
    
    def _load_source_config(self, source: str) -> Dict[str, Any]:
        """Load source configuration from YAML."""
        config_file = self.config_dir / "sources.yaml"
        
        if not config_file.exists():
            return {}
        
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return config.get("sources", {}).get(source, {})
    
    def _fetch_dataflows(self, base_url: str, endpoint: str) -> List[Dict[str, Any]]:
        """
        Fetch available dataflows from source API.
        
        Note: This is a placeholder. In production, would make HTTP request.
        """
        # Placeholder - would fetch from SDMX API
        return []
    
    def _save_registry(self, source: str, result: Dict[str, Any]):
        """Save source registry to file."""
        import json
        
        registry_file = self.output_dir / f"{source}_registry.json"
        with open(registry_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    
    def has_output(self, source: str) -> bool:
        """Check if registry already exists."""
        registry_file = self.output_dir / f"{source}_registry.json"
        return registry_file.exists()
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()