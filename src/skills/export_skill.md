# Export Skill

**Skill**: Metadata Export

## Description

Exports normalized metadata to target formats (CSV, JSON, Database). Generates data dictionaries and summary statistics.

## When to Use

- Final step of extraction pipeline
- Converting to analysis-ready formats
- Creating documentation (data dictionary)
- Generating statistics for reporting

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name |
| `normalized_files` | CSV | Yes | Output from Validate skill |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `json_exports` | JSON | Series and dimensions in JSON format |
| `data_dictionary` | JSON | Field definitions and descriptions |
| `summary` | JSON | Statistics and aggregations |

## Execution

```python
from src.skills.export import ExportSkill

skill = ExportSkill(config_dir, output_dir)
result = skill.execute("insee")
```

## Generated Files

### 1. Series Metadata JSON
`data/output/insee_series_metadata.json`

```json
[
  {
    "idbank": "001728915",
    "dataflow": "CNA-2010-DEP-APU",
    "dim_PERIODICITE": "A",
    "dim_INDICATEUR": "CNA_DEP_APU",
    ...
  }
]
```

### 2. Data Dictionary
`data/output/insee_data_dictionary.json`

```json
{
  "description": "INSEE BDM Time Series Metadata",
  "fields": [
    {
      "name": "idbank",
      "type": "string",
      "category": "identifier",
      "description": "Unique identifier for the time series"
    },
    {
      "name": "dim_PERIODICITE",
      "type": "string",
      "category": "dimension",
      "dimension": "PERIODICITE",
      "description": "Frequency (A=Annual, M=Monthly, Q=Quarterly)"
    }
  ]
}
```

### 3. Summary Statistics
`data/output/insee_summary.json`

```json
{
  "source": "INSEE BDM",
  "statistics": {
    "total_series": 186559,
    "total_dataflows": 228,
    "total_dimensions": 186,
    "total_dimension_values": 13334,
    "series_by_dataflow": {...},
    "values_per_dimension": {...}
  }
}
```

### 4. Dimensions JSON
`data/output/insee_dimensions.json`

Flat JSON version of dimensions.csv for easier programmatic access.

## Output Locations

All exports go to: `data/output/`