"""
Diff Skill

Tracks changes between versions of metadata.
"""

import csv
import hashlib
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class DiffSkill:
    """
    Skill for tracking changes between metadata versions.
    
    **Description**: Compares versions, tracks additions/removals, and generates
    changelog for ongoing maintenance.
    
    **Inputs**:
    - source: Source name
    - Current normalized files
    
    **Outputs**:
    - version history
    - changelog
    """
    
    description = "Tracks changes between versions of metadata"
    inputs = ["source"]
    outputs = ["version_history", "changelog"]
    
    def __init__(self, config_dir: Path, output_dir: Path):
        self.config_dir = Path(config_dir)
        self.output_dir = Path(output_dir)
        self.version_dir = self.output_dir / "versions"
        self.version_dir.mkdir(parents=True, exist_ok=True)
        self.normalized_dir = config_dir.parent / "data" / "normalized"
    
    def execute(self, source: str) -> Dict[str, Any]:
        """
        Execute the diff skill.
        
        Args:
            source: Name of the source
            
        Returns:
            Diff results
        """
        logger.info(f"Computing diff for source: {source}")
        
        # Get current files
        current_files = self._get_current_files(source)
        
        if not current_files:
            logger.warning(f"No current files found for {source}")
            return {"status": "no_data"}
        
        # Get previous version
        previous_version = self._load_previous_version(source)
        
        if not previous_version:
            logger.info(f"No previous version for {source}, creating initial version")
            self._save_version(source, current_files)
            return {"status": "initial_version", "source": source}
        
        # Compare
        diff = self._compute_diff(source, previous_version, current_files)
        
        # Save new version
        self._save_version(source, current_files)
        
        # Generate changelog if there are changes
        if diff["has_changes"]:
            self._generate_changelog(source, diff)
        
        return diff
    
    def _get_current_files(self, source: str) -> Dict[str, Any]:
        """Get current metadata files."""
        files = {}
        for f in self.normalized_dir.glob("*.csv"):
            files[f.stem] = {
                "path": str(f),
                "hash": self._compute_file_hash(f),
                "modified": f.stat().st_mtime
            }
        return files
    
    def _compute_file_hash(self, file_path: Path) -> str:
        """Compute hash of a file."""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def _load_previous_version(self, source: str) -> Optional[Dict[str, Any]]:
        """Load previous version metadata."""
        version_file = self.version_dir / f"{source}_versions.json"
        
        if not version_file.exists():
            return None
        
        with open(version_file, 'r', encoding='utf-8') as f:
            versions = json.load(f)
        
        return versions[-1] if versions else None
    
    def _save_version(self, source: str, files: Dict[str, Any]):
        """Save current version."""
        version_file = self.version_dir / f"{source}_versions.json"
        
        # Load existing versions
        if version_file.exists():
            with open(version_file, 'r', encoding='utf-8') as f:
                versions = json.load(f)
        else:
            versions = []
        
        # Add new version
        version_data = {
            "timestamp": datetime.now().isoformat(),
            "files": files
        }
        versions.append(version_data)
        
        # Keep only last 10 versions
        versions = versions[-10:]
        
        # Save
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(versions, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Saved version for {source}")
    
    def _compute_diff(
        self,
        source: str,
        previous: Dict[str, Any],
        current: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compute differences between versions."""
        diff = {
            "source": source,
            "has_changes": False,
            "added_files": [],
            "removed_files": [],
            "modified_files": [],
            "series_changes": {}
        }
        
        prev_files = previous.get("files", {})
        
        # Find added files
        for fname in current:
            if fname not in prev_files:
                diff["added_files"].append(fname)
                diff["has_changes"] = True
        
        # Find removed files
        for fname in prev_files:
            if fname not in current:
                diff["removed_files"].append(fname)
                diff["has_changes"] = True
        
        # Find modified files
        for fname in current:
            if fname in prev_files:
                if current[fname]["hash"] != prev_files[fname]["hash"]:
                    diff["modified_files"].append(fname)
                    diff["has_changes"] = True
        
        # Compare series counts
        if "series_metadata" in current and "series_metadata" in prev_files:
            prev_count = self._get_series_count(prev_files["series_metadata"]["path"])
            curr_count = self._get_series_count(current["series_metadata"]["path"])
            diff["series_changes"]["count_diff"] = curr_count - prev_count
            diff["has_changes"] = True
        
        return diff
    
    def _get_series_count(self, file_path: str) -> int:
        """Get number of series in file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return sum(1 for _ in f) - 1  # Subtract header
    
    def _generate_changelog(self, source: str, diff: Dict[str, Any]):
        """Generate changelog file."""
        changelog_file = self.version_dir / f"{source}_changelog.md"
        
        with open(changelog_file, 'w', encoding='utf-8') as f:
            f.write(f"# Changelog - {source}\n\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n\n")
            f.write("## Changes\n\n")
            
            if diff["added_files"]:
                f.write("### Added Files\n")
                for fn in diff["added_files"]:
                    f.write(f"- {fn}\n")
                f.write("\n")
            
            if diff["removed_files"]:
                f.write("### Removed Files\n")
                for fn in diff["removed_files"]:
                    f.write(f"- {fn}\n")
                f.write("\n")
            
            if diff["modified_files"]:
                f.write("### Modified Files\n")
                for fn in diff["modified_files"]:
                    f.write(f"- {fn}\n")
                f.write("\n")
            
            if "series_changes" in diff and "count_diff" in diff["series_changes"]:
                f.write(f"### Series Count Change\n")
                f.write(f"- Change: {diff['series_changes']['count_diff']:+d}\n")
        
        logger.info(f"Generated changelog: {changelog_file.name}")
    
    def has_output(self, source: str) -> bool:
        """Check if version history exists."""
        version_file = self.version_dir / f"{source}_versions.json"
        return version_file.exists()
    
    def get_version_history(self, source: str) -> List[Dict[str, Any]]:
        """Get version history for a source."""
        version_file = self.version_dir / f"{source}_versions.json"
        
        if not version_file.exists():
            return []
        
        with open(version_file, 'r', encoding='utf-8') as f:
            return json.load(f)