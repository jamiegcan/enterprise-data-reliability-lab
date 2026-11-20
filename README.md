# Enterprise Data Reliability Lab

A personal learning project exploring Python data ingestion,
validation, data quality, and reproducible data workflows.

## Week 1: File-Based Data Validation

The ingestion program reads synthetic bond records from CSV
or JSON, normalizes field types, applies business validation
rules, and produces valid-record and exception reports.

### Requirements

- Python 3.10 or later
  - How to check your Python version:
    - Windows: `python --version`
    - macOS/Linux: `python3 --version`
- No third-party packages required,
so no need to set up a virtual environment for now

#### Virtual environment setup

Here's how to create and activate your virtual environment
in case this program would require a third-party package
in a later update.

- Create the virtual environment `.venv`
  - Windows: `python -m venv .venv`
  - macOS/Linux: `python3 -m venv .venv`
- Activate the virtual environment
  - Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
  - Windows Command Prompt: `.venv\Scripts\activate.bat`
  - Git Bash on Windows: `source .venv/Scripts/activate`
  - macOS/Linux: `source .venv/bin/activate`
  - Once activated, you will see a `(.venv)` prefix in your terminal prompt
- Verify the virtual environment
  - `python -c "import sys; print(sys.executable)"`
  - The output path should end in `.venv\Scripts\python.exe`
  - Python scripts will run from this environment instead of from
  your local installation
- To leave the environment, run `deactivate` in your terminal

### Run

Go to the `week01` directory:

```bash
cd week01
```

Then:

```bash
python ingest.py
```

### Outputs

- `output/exceptions.csv`
- `output/valid_bonds.csv`

The `output` directory will be created automatically
by the script if it doesn't exist yet.
