# Normalize Skill

**Skill**: Metadata Normalization

## Description

Transforms raw metadata into normalized, structured format. Parses concatenated strings, maps codes to labels, and flattens nested structures.

## When to Use

- Converting raw CSV to flat tabular format
- Mapping dimension codes to human-readable labels
- Creating standardized dimension reference tables
- Preparing data for validation and export

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name |
| `raw_files` | CSV | Yes | Output from Extract skill |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `series_metadata` | CSV | Flattened series with dimension columns |
| `dimensions` | CSV | Dimension reference with codes and labels |

## Execution

```python
from src.skills.normalize import NormalizeSkill

skill = NormalizeSkill(config_dir, data_dir)
result = skill.execute("insee")
```

## Processing Steps

### 1. Load Code Mappings
Loads `liste_variables_modalites.csv` into memory for code-to-label lookup.

### 2. Normalize Series File
Transforms `correspondance_idbank_dimension.csv`:

**Input format:**
```
famille;idbank;list_mod;list_var
CNA-2010-DEP-APU;001728915;A.CNA_DEP_APU.S13112...;PERIODICITE.INDICATEUR...
```

**Output format:**
```
idbank,dataflow,dim_PERIODICITE,dim_INDICATEUR,...
001728915,CNA-2010-DEP-APU,A,CNA_DEP_APU,...
```

### 3. Create Dimensions Reference
Flattens dimension codes and labels:

```
dimension_code,dimension_label_fr,dimension_label_en,value_code,value_label_fr,value_label_en
ZONE_GEO,Zone géographique,Reference area,FE,France,France
```

## Output Locations

- `data/normalized/series_metadata.csv`
- `data/normalized/dimensions.csv`

## Statistics

- ~186,500 series normalized
- 186 unique dimensions
- ~13,300 dimension-value pairs