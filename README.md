# INSEE Metadata Extraction

Extraction pipeline for INSEE BDM (Banque de Données Macro) metadata.

## Project Structure

```
src/
├── agents/           # Agent modules
│   ├── orchestrator.py
│   ├── source_discovery.py
│   ├── extractor.py
│   ├── normalizer.py
│   ├── validator.py
│   ├── exporter.py
│   └── diff_tracker.py
├── config/           # Configuration files
│   ├── sources.yaml
│   └── dimension_schema.json
└── utils/            # Utility modules
    ├── sdmx_parser.py
    └── code_mapper.py
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from src.agents.orchestrator import Orchestrator

# Initialize orchestrator
orch = Orchestrator()

# Run full extraction pipeline
result = orch.run(source="insee", output_dir="data/output")
```

## Agent Architecture

| Agent | Purpose |
|-------|---------|
| **Orchestrator** | Workflow coordination, state management |
| **Source Discovery** | API/endpoint cataloging |
| **Extractor** | Data download & parsing |
| **Normalizer** | Structure transformation |
| **Validator** | Schema validation |
| **Exporter** | Output generation |
| **Diff Tracker** | Version comparison |