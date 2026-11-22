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

## File-Based Data Ingestion and Validation

The ingestion program (located at `week01/ingest.py`) reads synthetic
bond records from CSV or JSON, normalizes field types, applies
business validation rules, and produces valid-record and exception reports.

### Requirements

- Python 3.10 or later
  - Check your Python version using your terminal:
    - Windows: `python --version`
    - macOS/Linux: `python3 --version`
  - [Download Python](https://www.python.org/downloads/) if not yet installed
- No third-party packages required as of this release

### Virtual environment setup

If the program would require a third-party package in a later update,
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

### Running the program

From the repository root, navigate to the `week01` directory:

```bash
cd week01
```

Then, run the program directly from your virtual environment:

```bash
..\.venv\Scripts\python.exe ingest.py
```

If you chose Method 2 and have the `(.venv)` prefix
on your terminal, you can just run:

```bash
python ingest.py
```

### Outputs

If run successfully, the program generates two CSV files:

- `output/exceptions.csv` - bonds that failed business validation rules
(expected count: 7 out of 10 records)
- `output/valid_bonds.csv` - bonds that passed business validation rules
(expected count: 3 out of 10 records)

The `output` directory will be created inside `week01` automatically
by the program if it doesn't exist yet.

### Known limitations

- The input filename and format are currently hardcoded.
These have to be changed directly inside `ingest.py`.
- The program uses relative paths, so the current working directory matters.
A "file not found" error is typically due to being in the wrong directory,
so verify your current working directory in your terminal.
- Input files are loaded fully into memory. The current synthetic
CSV and JSON input files contain 10 records each.
- Missing required columns may raise errors.
- The program supports only a small set of business rules: missing
or invalid instrument ID, unsupported currency, invalid price.
- The program has only been tested using Python 3.13.7 on Windows,
not yet across other Python versions and operating systems.
