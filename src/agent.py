"""
Metadata Extraction Agent

Single agent with specialized skills for metadata extraction from statistical sources.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class MetadataExtractionAgent:
    """
    Single agent with multiple skills for metadata extraction.
    
    Skills available:
    - discover: Find and catalog data sources
    - extract: Download and parse raw metadata
    - normalize: Transform to structured format
    - validate: Check schema and referential integrity
    - export: Output to target formats
    - diff: Track version changes
    """
    
    def __init__(
        self,
        config_dir: str = "src/config",
        output_dir: str = "data/output",
        data_dir: str = "data"
    ):
        self.config_dir = Path(config_dir)
        self.output_dir = Path(output_dir)
        self.data_dir = Path(data_dir)
        
        # Ensure directories exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Agent state (shared across skills)
        self.state: Dict[str, Any] = {
            "started_at": None,
            "completed_at": None,
            "source": None,
            "current_skill": None,
            "skill_results": {},
            "errors": []
        }
        
        # Initialize skill modules
        self._init_skills()
    
    def _init_skills(self):
        """Initialize all skill modules."""
        from .skills.discover import DiscoverSkill
        from .skills.extract import ExtractSkill
        from .skills.normalize import NormalizeSkill
        from .skills.validate import ValidateSkill
        from .skills.export import ExportSkill
        from .skills.diff import DiffSkill
        
        self.skills = {
            "discover": DiscoverSkill(self.config_dir, self.data_dir),
            "extract": ExtractSkill(self.config_dir, self.data_dir),
            "normalize": NormalizeSkill(self.config_dir, self.data_dir),
            "validate": ValidateSkill(self.config_dir, self.data_dir),
            "export": ExportSkill(self.config_dir, self.output_dir),
            "diff": DiffSkill(self.config_dir, self.output_dir)
        }
        
        logger.info(f"Initialized {len(self.skills)} skills: {list(self.skills.keys())}")
    
    def run(
        self,
        source: str = "insee",
        skills: Optional[List[str]] = None,
        force: bool = False
    ) -> Dict[str, Any]:
        """
        Run the agent with specified skills.
        
        Args:
            source: Source name (e.g., 'insee', 'eurostat')
            skills: List of skills to run (default: all)
            force: Force re-execution even if outputs exist
            
        Returns:
            Dictionary with execution results
        """
        self.state["started_at"] = datetime.now().isoformat()
        self.state["source"] = source
        
        # Default: run all skills in order
        if skills is None:
            skills = ["discover", "extract", "normalize", "validate", "export"]
        
        logger.info(f"Starting agent for source: {source}")
        logger.info(f"Skills to execute: {skills}")
        
        try:
            for skill_name in skills:
                self._run_skill(source, skill_name, force)
            
            self.state["status"] = "success"
            
            # Run diff if not forced
            if not force and "diff" in self.skills:
                self._run_skill(source, "diff", force)
        
        except Exception as e:
            self.state["status"] = "failed"
            self.state["errors"].append({
                "skill": self.state.get("current_skill", "unknown"),
                "error": str(e)
            })
            logger.error(f"Agent failed: {e}")
            raise
        
        finally:
            self.state["completed_at"] = datetime.now().isoformat()
        
        return self.state
    
    def _run_skill(self, source: str, skill_name: str, force: bool):
        """Execute a single skill."""
        if skill_name not in self.skills:
            raise ValueError(f"Unknown skill: {skill_name}")
        
        self.state["current_skill"] = skill_name
        skill = self.skills[skill_name]
        
        logger.info(f"Executing skill: {skill_name}")
        
        # Check if skill should run (skip if output exists and not forced)
        if not force and skill.has_output(source):
            logger.info(f"Skill {skill_name} already has output, skipping (use --force to re-run)")
            return
        
        # Execute skill
        result = skill.execute(source)
        
        # Store result
        self.state["skill_results"][skill_name] = result
        
        logger.info(f"Skill {skill_name} completed")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status."""
        return self.state.copy()
    
    def run_skill(self, skill_name: str, source: str = "insee") -> Dict[str, Any]:
        """
        Run a specific skill independently.
        
        Args:
            skill_name: Name of the skill to run
            source: Source name
            
        Returns:
            Skill execution result
        """
        if skill_name not in self.skills:
            raise ValueError(f"Unknown skill: {skill_name}")
        
        return self.skills[skill_name].execute(source)
    
    def list_skills(self) -> List[str]:
        """List all available skills."""
        return list(self.skills.keys())
    
    def get_skill_info(self, skill_name: str) -> Dict[str, Any]:
        """Get information about a skill."""
        if skill_name not in self.skills:
            raise ValueError(f"Unknown skill: {skill_name}")
        
        skill = self.skills[skill_name]
        return {
            "name": skill_name,
            "description": skill.description,
            "inputs": skill.inputs,
            "outputs": skill.outputs
        }