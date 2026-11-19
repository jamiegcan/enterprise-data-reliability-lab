# Enterprise Data Reliability Lab

A personal learning project exploring Python data ingestion,
validation, data quality, and reproducible data workflows.

## Week 1: File-Based Data Validation

The ingestion program reads synthetic bond records from CSV
or JSON, normalizes field types, applies business validation
rules, and produces valid-record and exception reports.

### Requirements

- Python 3.10 or later
- No third-party packages required

### Run

From the `week01` directory:

    python ingest.py

### Outputs

- `output/exceptions.csv`
- `output/valid_bonds.csv`

The `output` directory must exist before running the script.
