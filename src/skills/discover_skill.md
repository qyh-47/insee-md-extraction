# Discover Skill

**Skill**: Metadata Source Discovery

## Description

Discovers and catalogs available data sources, APIs, and endpoints from statistical agencies (INSEE, Eurostat, etc.).

## When to Use

- Initial setup of a new data source
- Exploring available APIs and endpoints
- Cataloging dataflows and their structures
- Verifying source accessibility

## Inputs

| Input | Type | Required | Description |
|-------|------|----------|-------------|
| `source` | string | Yes | Source name (e.g., 'insee', 'eurostat') |

## Outputs

| Output | Type | Description |
|--------|------|-------------|
| `source_registry` | JSON | Catalog of endpoints and dataflows |

## Execution

```python
from src.skills.discover import DiscoverSkill

skill = DiscoverSkill(config_dir, data_dir)
result = skill.execute("insee")
```

## Configuration

Source configurations are defined in `src/config/sources.yaml`:

```yaml
insee:
  name: "INSEE BDM"
  base_url: "https://bdm.insee.fr/series/sdmx"
  endpoints:
    dataflow: "/dataflow"
    series: "/data/SERIES_BDM"
```

## Features

- Loads source configuration from YAML
- Fetches dataflow list from SDMX API
- Saves registry to `data/processed/{source}_registry.json`
- Checks for existing output to enable incremental runs

## Error Handling

- Returns error if source not found in configuration
- Logs warnings for API connectivity issues
- Continues with empty dataflows if API unreachable