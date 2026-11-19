import csv
import json
import datetime
from pathlib import Path

# TODO: Handle exceptions and exit(1) terminations in main() instead of per function (identified after review)

def read_csv(path):
    try:
        with open(path, "r", encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError:
        print(f"ERROR: Missing file: {path}. Exiting...")
        exit(1)
    except PermissionError:
        print(f"ERROR: No permission to read file: {path}. Exiting...")
        exit(1)

def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"ERROR: Missing file: {path}. Exiting...")
        exit(1)
    except PermissionError:
        print(f"ERROR: No permission to read file: {path}. Exiting...")
        exit(1)
    except json.JSONDecodeError:
        print(f"ERROR: Malformed JSON found in {path}. Exiting...")
        exit(1)

def read_source(source_format):
    if source_format == "csv":
        source = "bonds.csv" # Hardcoded for now
        return source, read_csv(source)
    elif source_format == "json":
        source = "bonds.json" # Hardcoded for now
        return source, read_json(source)
    else:
        print(f"ERROR: Invalid source format: {source_format}. Only \"csv\" or \"json\" is accepted. Exiting...")
        exit(1)

def normalize_bond(raw_bond):
    # Convert ID to int
    try:
        normalized_id = int(raw_bond["id"])
    # Handle invalid ID values
    except (ValueError, TypeError):
        normalized_id = None # Use None rather than 0 for malformed IDs

    # Convert blank currency to None
    # Don't silently convert an unsupported currency into a supported one
    normalized_currency = raw_bond["currency"] or None

    # Convert price to float
    try:
        normalized_price = float(raw_bond["price"])
    # Handle invalid price values
    except (ValueError, TypeError):
        normalized_price = None

    # Return a new dictionary with the normalized values
    # without modifying the original dictionary
    return {
        "id": normalized_id,
        "currency": normalized_currency,
        "price": normalized_price
    }

def validate_bond(normalized_bond):
    errors = []

    if normalized_bond["id"] is None:
        errors.append("Missing or invalid instrument ID")

    if normalized_bond["currency"] not in ["USD", "CAD", "EUR"]:
        errors.append("Unsupported currency")

    if normalized_bond["price"] is None or normalized_bond["price"] <= 0:
        errors.append("Invalid price")

    return errors

def process_bonds(bonds):
    valid_bonds = []
    invalid_bonds = []

    for raw_bond in bonds:
        # Normalize the bond
        normalized_bond = normalize_bond(raw_bond)
        # Validate the normalized bond
        bond_errors = validate_bond(normalized_bond)
        # Append to the appropriate collection
        if not bond_errors:
            valid_bonds.append(normalized_bond)
        else:
            invalid_bond = {
                "raw": raw_bond,
                "normalized": normalized_bond,
                "errors": bond_errors
            }
            invalid_bonds.append(invalid_bond)

    return valid_bonds, invalid_bonds

def calculate_pass_rate(valid_bonds, all_raw_bonds):
    if not all_raw_bonds:
        return 0.0 # Bug fix added after review
    
    return (len(valid_bonds) / len(all_raw_bonds)) * 100

def generate_exception_report_csv(invalid_bonds, exceptions_filename):
    with open(exceptions_filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["raw_id", "raw_currency", "raw_price", "errors"], 
            delimiter=","
        )

        writer.writeheader()

        for invalid_bond in invalid_bonds:
            exception_row = {
                "raw_id": invalid_bond["raw"]["id"],
                "raw_currency": invalid_bond["raw"]["currency"],
                "raw_price": invalid_bond["raw"]["price"],
                "errors": "; ".join(invalid_bond["errors"])
            }
            #print(exception_row) # For testing purposes
            writer.writerow(exception_row)

    return "Exceptions file successfully generated:"

def generate_valid_bonds_csv(valid_bonds, valid_bonds_filename):
    with open(valid_bonds_filename, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "currency", "price"], 
            delimiter=","
        )

        writer.writeheader()
        writer.writerows(valid_bonds)

    return "Valid bonds file successfully generated:"

#------------------------------------------------------------#

def main():
    # Ingest the raw file
    source_format = "json" # Hardcoded "csv" OR "json" for now
    source, all_raw_bonds = read_source(source_format) # source = "bonds.csv" OR "bonds.json" for now
    #print(all_raw_bonds, "\n") # For testing purposes

    # Process each bond record and sort into valid and invalid records
    valid_bonds, invalid_bonds = process_bonds(all_raw_bonds)

    # Print the output in the console
    print(f"Source: {source}")
    print(f"Total records: {len(all_raw_bonds)}")
    print(f"Valid records: {len(valid_bonds)}")
    print(f"Invalid records: {len(invalid_bonds)}")
    print("\nInvalid records:")
    for invalid_bond in invalid_bonds:
        print("ID:", invalid_bond["raw"]["id"], "|", "Errors:", invalid_bond["errors"])

    # Print a simple quality metric
    pass_rate = calculate_pass_rate(valid_bonds, all_raw_bonds)
    print(f"\nPass rate: {pass_rate}%")

    # Write an exception report in a csv file
    while True:
        try:
            exceptions_filename = "output/exceptions.csv"
            exceptions_report_status = generate_exception_report_csv(invalid_bonds, exceptions_filename)
            print(exceptions_report_status, exceptions_filename)
            break
        except FileNotFoundError:
            # fix/output-directory: create the "output" directory if it doesn't exist yet
            Path("output").mkdir(exist_ok=True)
        except Exception as e:
            print(f"ERROR: Failure in generating {exceptions_filename} due to unexpected error: {e}. Exiting...")
            exit(1)

    # Write all valid bonds in another csv file
    while True:
        try:
            valid_bonds_filename = "output/valid_bonds.csv"
            valid_bonds_status = generate_valid_bonds_csv(valid_bonds, valid_bonds_filename)
            print(valid_bonds_status, valid_bonds_filename)
            break
        except FileNotFoundError:
            # fix/output-directory: create the "output" directory if it doesn't exist yet
            Path("output").mkdir(exist_ok=True)
        except Exception as e:
            print(f"ERROR: Failure in generating {exceptions_filename} due to unexpected error: {e}. Exiting...")
            exit(1)

#------------------------------------------------------------#

if __name__ == "__main__":
    start_time = datetime.datetime.now()
    print("Time started:", start_time, "\n")
    main()
    end_time = datetime.datetime.now()
    print("\nTime ended:", end_time)
