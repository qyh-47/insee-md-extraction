# Extract Skill

**Skill**: Metadata Extraction

## Description

Downloads and parses raw metadata files from data sources. Handles CSV, ZIP, and SDMX/XML formats.

## When to Use

- Initial download of metadata files
- Updating with new file versions
- Parsing SDMX API responses
- Handling large file downloads with pagination

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name (e.g., 'insee') |
| `force` | boolean | No | Force re-download even if files exist |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `raw_files` | CSV/ZIP | Downloaded raw metadata files |

## Execution

```python
from src.skills.extract import ExtractSkill

skill = ExtractSkill(config_dir, data_dir)
result = skill.execute("insee")
```

## INSEE Specific

Downloads two main metadata files:

1. **correspondance_idbank_dimension.csv** (~186K rows)
   - Maps each time series (idbank) to its dimensions
   - Contains: famille, idbank, list_mod, list_var

2. **liste_variables_modalites.csv** (~13K rows)
   - Dimension codes and labels (French/English)
   - Contains: VAR_CODE, VAR_LIBFR, VAR_LIBEN, MOD_CODE, MOD_LIBFR, MOB_LIBEN

## Features

- Automatic ZIP extraction
- Falls back to existing files if download fails
- Timeout protection (120s)
- Progress logging

## File Locations

- Raw downloads: `data/raw/`
- Extracted CSVs: `data/`
- Source: https://www.insee.fr/fr/statistiques/fichier/2862759/