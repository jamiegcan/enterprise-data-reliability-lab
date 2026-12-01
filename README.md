# Enterprise Data Reliability Lab

A weekly personal learning project exploring Python data ingestion,
validation, data quality, and reproducible data workflows.

## Get a copy of this project

Clone this project first into your computer to be able to run its programs.

- Choose a folder you would like to copy this project's files to,
then copy its path (right-click > "Copy as path" or similar depending
on your operating system).
Sample path for a typical Windows desktop folder:

```bash
"C:\Users\username\Desktop"
```

- Open your terminal of choice and navigate to that folder:

```bash
cd "C:\Users\username\Desktop"
```

- Then, create your copy by cloning this project:

```bash
git clone https://github.com/jamiegcan/enterprise-data-reliability-lab.git
```

- Run this every time to update your copy's contents to the lastest version:

```bash
git pull origin main
```

## Requirements

- Python 3.10 or later
  - Check your Python version using your terminal:
    - Windows: `python --version`
    - macOS/Linux: `python3 --version`
  - [Download Python](https://www.python.org/downloads/) if not yet installed

### Virtual environment setup

For programs that require third-party packages,
setting up your virtual environment now makes sure that the program
would run independently of your local Python installation and have
all the package dependencies the program needs.

#### Create your virtual environment

- Windows: `python -m venv .venv`
- macOS/Linux: `python3 -m venv .venv`
- Either command will generate a `.venv` folder at the repository root

#### Running the program from your virtual environment

- Method 1 (Recommended): Run your virtual environment directly

```bash
..\.venv\Scripts\python.exe [program].py
```

- Method 2: Activate your virtual environment
  - Activate it based on the terminal you're using:
    - Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
    - Windows Command Prompt: `.venv\Scripts\activate.bat`
    - Git Bash on Windows: `source .venv/Scripts/activate`
    - macOS/Linux: `source .venv/bin/activate`
  - Once activated, you will see a `(.venv)` prefix in your terminal prompt
  - Verify the virtual environment
    - `python -c "import sys; print(sys.executable)"`
    (use `python3` for macOS/Linux)
    - The output path should end in `.venv\Scripts\python.exe`
    - Python scripts will run from this environment instead of from
    your local Python installation
  - To leave the environment, enter `deactivate` in your terminal

## File-Based Data Ingestion and Validation

Location: `week01/ingest.py`

This simple ingestion program reads synthetic
bond records from CSV or JSON, normalizes field types, applies
business validation rules, and produces valid-record and exception reports.
The program uses only standard-library modules.

### Inputs

Two input files come with the program in the same `week01` directory.
They contain the same simplified and synthetic bond records, just expressed in
different formats. The program ingests one of them, but not both at a time.

- `bonds.csv`
- `bonds.json`  

### Running the program

From the repository root, navigate to the `week01` directory:

```bash
cd week01
```

Since this program has no third-party modules,
you can run it from your local Python installation:

```bash
python ingest.py
```

Optional: run the program directly from your virtual environment:

```bash
..\.venv\Scripts\python.exe ingest.py
```

If you chose Method 2 and have the `(.venv)` prefix
on your terminal, `python ingest.py` works too.

### Outputs

If run successfully, the program generates two CSV files:

- `output/exceptions.csv` - bonds that failed business validation rules
(expected count: 7 out of 10 records)
- `output/valid_bonds.csv` - bonds that passed business validation rules
(expected count: 3 out of 10 records)

The `output` directory will be created inside `week01` automatically
by the program if it doesn't exist yet.

### Known limitations

- The program has only been tested using Python 3.13.7 on Windows.
Compatibility with other Python versions and operating systems
is not guaranteed.
- The input filename and format are currently hardcoded.
These have to be changed directly inside `ingest.py`.
- The program uses relative paths, so the current working
directory (`week01`) matters. A "file not found" error is
typically due to being in the wrong directory, so verify
your current working directory in your terminal.
- Input files are loaded fully into memory. The current
synthetic CSV and JSON input files contain 10 records each.
- Missing required columns may raise errors.
- The program supports only a small set of business rules: missing
or invalid instrument ID, unsupported currency, invalid price.

## Bond Data Transformation with pandas

Location: `week03/transform.py`

This ingestion program introduces
more complex data transformation operations using pandas. It reads
synthetic bond and issuer records from CSV, normalizes bond field
types, validates and deduplicates bond records, and enriches bond
records with validated issuer records. Multiple business validation
rules are applied throughout these data transformation stages.

### Business validation rules

| Business rule ID | Business rule | What happens if violated? |
| ---------------- | ------------- | ------------------------- |
| BR-00 | Input files should be present and non-empty | Stop program |
| BR-01 | Bond ID must be a valid integer | Reject violating records |
| BR-02 | Currency must be USD, CAD or EUR | Reject violating records |
| BR-03 | Price must be a finite positive number | Reject violating records |
| BR-04 | Exact duplicate records must not be delivered twice | Retain first occurrence; report redundant rows |
| BR-05 | Conflicting records sharing a bond ID must not be resolved arbitrarily | Reject all conflicting occurrences |
| BR-06 | Issuer ID must be populated and a valid integer | Reject violating records |
| BR-07 | Issuer ID must exist in the issuer master | Reject violating records |
| BR-08 | Issuer master IDs must be valid, populated and unique | Stop program |

### Inputs

Two input files come with the program in the same `week03` directory,
one for bonds and another for issuers.

- `bonds.csv`
- `issuers.csv`  

### Running the program

From the repository root, navigate to the `week03` directory:

```bash
cd week03
```

Since this program now uses third-party modules, you need to install
them in your virtual environment:

```bash
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Then, run the program directly from your virtual environment:

```bash
..\.venv\Scripts\python.exe transform.py
```

If you chose Method 2 and have the `(.venv)` prefix
on your terminal, `python transform.py` works too.

### Outputs

After enriching bond data with issuer data, if the program's own
reconciliation check passes, it generates three CSV files:

- `output/enriched_bonds.csv` - bonds that passed business validation rules
(expected count: 6 out of 17 records)
- `output/bond_exceptions.csv` - bonds that failed business validation rules
(expected count: 11 out of 17 records)
- `output/country_summary.csv` - simple aggregated statistics by country
and currency.

If a duplicate or invalid issuer ID is found in the issuer file,
the program stops (following BR-08) and generates
`output/issuer_exceptions.csv` containing the offending issuer IDs.

The three other CSV files are not generated if there are issuer
exceptions or if the reconciliation check fails.

The `output` directory will be created inside `week03` automatically
by the program if it doesn't exist yet.

### Known limitations

- The program requires third-party modules and is best run in a
virtual environment which you need to set up manually.
Module versions being used are listed in `requirements.txt`.
Compatibility with other third-party module versions is not guaranteed.
- The program has only been tested using Python 3.13.7 on Windows.
Compatibility with other Python versions and operating systems
is not guaranteed.
- The input filenames are currently hardcoded.
These have to be changed directly inside `transform.py`.
- The program uses relative paths, so the current working
directory (`week03`) matters. A "file not found" error is
typically due to being in the wrong directory, so verify
your current working directory in your terminal.
- Input files are loaded fully into memory. The current synthetic
input files contain 17 bond records and 5 issuer records.
- Missing required columns or unexpected columns and schemas may raise errors.
- There is no explicit handling yet of fractional and infinite bond
and issuer IDs. ID are expected to be integers, and casting fractional
or infinite IDs to integers might stop the program.
- The program currently implements only count-based reconciliation,
not record-level reconciliation. A record might have been lost while
reconciliation counts remain as expected.
- The program supports an expanded yet relatively small set of
business rules.
