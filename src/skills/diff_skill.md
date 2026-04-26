# Diff Skill

**Skill**: Version Comparison & Change Tracking

## Description

Tracks changes between metadata versions. Compares current output with previous, identifies additions/removals, and generates changelogs.

## When to Use

- Ongoing maintenance and updates
- Tracking metadata changes over time
- Generating change logs for audit
- Understanding data source updates

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name |
| `normalized_files` | CSV | Yes | Current normalized output |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `version_history` | JSON | List of all versions with timestamps |
| `changelog` | Markdown | Human-readable change log |

## Execution

```python
from src.skills.diff import DiffSkill

skill = DiffSkill(config_dir, output_dir)
result = skill.execute("insee")
```

## How It Works

### Version Storage
- Stores up to 10 previous versions
- Each version includes:
  - Timestamp
  - File hashes (MD5)
  - Modified timestamps

### Change Detection
Compares current vs previous version:

| Change Type | Detection Method |
|-------------|------------------|
| Added files | File exists in current, not in previous |
| Removed files | File existed in previous, not in current |
| Modified files | Same filename, different hash |
| Series count | Row count difference in series_metadata.csv |

## Output Files

### Version History
`data/output/versions/insee_versions.json`

```json
[
  {
    "timestamp": "2026-04-23T10:00:00",
    "files": {
      "series_metadata": {"hash": "abc123", ...},
      "dimensions": {"hash": "def456", ...}
    }
  }
]
```

### Changelog
`data/output/versions/insee_changelog.md`

```markdown
# Changelog - insee

Generated: 2026-04-23T10:30:00

## Changes

### Modified Files
- series_metadata

### Series Count Change
- Change: +150
```

## Use Cases

1. **Monthly updates** - Track what changed when INSEE releases new files
2. **Audit trail** - Maintain history of all extractions
3. **Debugging** - Identify when issues were introduced
4. **Reporting** - Show stakeholders what changed between versions