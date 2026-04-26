# Validate Skill

**Skill**: Metadata Validation

## Description

Validates schema and referential integrity of normalized metadata. Checks for duplicates, missing values, and code consistency.

## When to Use

- After normalization, before export
- Quality assurance checks
- Identifying data issues
- Generating validation reports

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name |
| `normalized_files` | CSV | Yes | Output from Normalize skill |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `validation_report` | JSON | Detailed validation results |

## Execution

```python
from src.skills.validate import ValidateSkill

skill = ValidateSkill(config_dir, data_dir)
result = skill.execute("insee")
```

## Validation Checks

### Series File Checks
| Check | Description | Severity |
|-------|-------------|----------|
| Required columns | idbank, dataflow must exist | Error |
| idbank uniqueness | No duplicate series IDs | Error |
| Empty idbank | Series must have ID | Warning |
| Empty dataflow | Series must belong to dataflow | Warning |

### Dimensions File Checks
| Check | Description | Severity |
|-------|-------------|----------|
| Required columns | All 6 columns must exist | Error |
| Empty dimension labels | Dimension must have French/English labels | Warning |
| Empty value labels | Value must have French/English labels | Warning |

## Output

Saved to: `data/normalized/validation_report.json`

```json
{
  "source": "insee",
  "valid": true,
  "errors": [],
  "warnings": [],
  "series_validation": {
    "stats": {
      "total_rows": 186559,
      "unique_idbanks": 186559
    }
  },
  "dimensions_validation": {
    "stats": {
      "total_dimensions": 186,
      "total_values": 13334
    }
  }
}
```

## Error Handling

- Sets `valid: false` if any error-level issues found
- Continues validation even if warnings found
- Provides detailed error/warning lists