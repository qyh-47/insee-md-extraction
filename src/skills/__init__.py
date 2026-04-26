"""
Base Skill Class

Abstract base class for all skills.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional


class BaseSkill(ABC):
    """
    Abstract base class for skills.
    
    Each skill should:
    - Define description, inputs, outputs
    - Implement execute() method
    - Implement has_output() to check if output exists
    """
    
    description: str = ""
    inputs: List[str] = []
    outputs: List[str] = []
    
    def __init__(self, config_dir: Path, data_dir: Path):
        self.config_dir = Path(config_dir)
        self.data_dir = Path(data_dir)
    
    @abstractmethod
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the skill.
        
        Args:
            source: Source name
            
        Returns:
            Execution result dictionary
        """
        pass
    
    def has_output(self, source: str) -> bool:
        """
        Check if skill output already exists.
        
        Args:
            source: Source name
            
        Returns:
            True if output exists, False otherwise
        """
        return False
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _load_source_config(self, source: str) -> Dict[str, Any]:
        """Load source configuration."""
        import yaml
        
        config_file = self.config_dir / "sources.yaml"
        if not config_file.exists():
            return {}
        
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return config.get("sources", {}).get(source, {})