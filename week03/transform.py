import datetime
from pathlib import Path
import pandas as pd
import numpy as np

error_messages = {
    "is_invalid_id": "BR-01 Missing or invalid bond ID",
    "is_invalid_currency": "BR-02 Unsupported currency",
    "is_invalid_price": "BR-03 Missing or invalid price",
    "is_exact_duplicate": "BR-04 Redundant exact duplicate record",
    "is_conflicting_duplicate": "BR-05 Conflicting duplicate records found",
    "bond_missing_issuer_id": "BR-06 Missing or invalid bond issuer ID",
    "bond_issuer_id_not_in_master": "BR-07 Bond issuer ID not in issuer master"
}

#------------------------------------------------------------#

def read_source(filename_raw_bonds, filename_raw_issuers):
    df_bonds = pd.read_csv(
        filename_raw_bonds,
        dtype=str,
        keep_default_na=False
    )

    df_issuers = pd.read_csv(
        filename_raw_issuers,
        dtype=str,
        keep_default_na=False
    )

    return df_bonds, df_issuers

def normalize_integer_column(series):
    # Convert column to numeric
    numeric = pd.to_numeric(
        series,
        errors="coerce"
    )

    # Mask non-finite values & fractional values
    valid_integer = (
        np.isfinite(numeric)
        & (numeric % 1 == 0)
    )

    # Return a nullable integer Series
    return numeric.where(valid_integer).astype("Int64")

def normalize_bonds(df_bonds):
    # Add a source-record number to identify unique rows in the raw columns
    df_bonds["source_row"] = range(1, len(df_bonds) + 1)

    # Make separate "raw" (prefixed) and "normalized" (unprefixed) columns
    # while keeping both columns in one df
    df_bonds["raw_id"] = df_bonds["id"]
    df_bonds["raw_issuer_id"] = df_bonds["issuer_id"]
    df_bonds["raw_currency"] = df_bonds["currency"]
    df_bonds["raw_price"] = df_bonds["price"]

    # Normalize ids into valid integers
    df_bonds["id"] = normalize_integer_column(df_bonds["id"])

    # Normalize issuer_ids into valid integers
    df_bonds["issuer_id"] = normalize_integer_column(df_bonds["issuer_id"])

    # Normalize currencies while representing nulls as pd.NA.
    # This so far retains non-null values
    # that are invalid according to business rules.
    df_bonds["currency"] = df_bonds["currency"].replace("", pd.NA)

    # Normalize prices into floats 
    # while representing non-float raw prices (null, "N/A") as NaN
    df_bonds["price"] = pd.to_numeric(
        df_bonds["price"],
        errors="coerce"
    )

    return df_bonds

def validate_bonds(df_bonds):
    # [BR-01] Bond ID must be a valid integer
    # Failure handling: Reject violating records
    df_bonds["is_invalid_id"] = df_bonds["id"].isna()

    # [BR-02] Currency must be USD, CAD or EUR
    # Failure handling: Reject violating records
    df_bonds["is_invalid_currency"] = ~df_bonds["currency"].isin(["USD", "CAD", "EUR"])

    df_bonds["is_invalid_currency"] = df_bonds["is_invalid_currency"].fillna(True)

    # [BR-03] Price must be a finite positive number
    # Failure handling: Reject violating records
    df_bonds["is_invalid_price"] = ( 
        (df_bonds["price"] <= 0)
        | ~np.isfinite(df_bonds["price"])
    )

    # Validate the whole bond based on the above attributes
    df_bonds["is_invalid_bond"] = (
        df_bonds["is_invalid_id"] 
        | df_bonds["is_invalid_currency"] 
        | df_bonds["is_invalid_price"]
    )

    # Store business rule violations in a separate df
    df_bond_field_errors = df_bonds[df_bonds["is_invalid_bond"]].copy()

    df_bond_field_errors["rejection_stage"] = "validate_bonds"

    # Drop invalid bond records after we have stored them
    df_bonds = df_bonds[~df_bonds["is_invalid_bond"]].copy()

    return df_bonds, df_bond_field_errors

def deduplicate_bonds(df_bonds):
    # Define which columns should be unique per record
    business_columns = [
        "id",
        "issuer_id",
        "currency",
        "price"
    ]

    # [BR-04] Exact duplicate records must not be delivered twice
    # Failure handling: Retain first occurrence; report redundant rows
    df_bonds["is_exact_duplicate"] = df_bonds.duplicated(
            subset=business_columns,
            keep="first"
    )

    # Store BR-04 violations in a separate df
    df_exact_duplicate_bonds = df_bonds[df_bonds["is_exact_duplicate"]].copy()

    df_exact_duplicate_bonds["rejection_stage"] = "deduplicate_bonds"

    # Drop exact duplicates after we have identified them
    df_bonds_minus_dedup = df_bonds.drop_duplicates(
        subset=business_columns,
        keep="first"
    )

    # [BR-05] Conflicting records sharing a bond ID must not be resolved arbitrarily
    # Failure handling: Reject *all* conflicting occurrences
    df_bonds_minus_dedup["is_conflicting_duplicate"] = df_bonds_minus_dedup.duplicated(
            subset=["id"],
            keep=False
    ).copy()

    # Store BR-05 violations in a separate df
    # Record human-readable rejection stage and error messages
    df_conflicting_duplicate_bonds = df_bonds_minus_dedup[df_bonds_minus_dedup["is_conflicting_duplicate"]].copy()

    df_conflicting_duplicate_bonds["rejection_stage"] = "deduplicate_bonds"

    # Drop conflicting duplicates after we have identified them
    df_bonds_minus_dedup_confl = df_bonds_minus_dedup.drop_duplicates(
            subset=["id"],
            keep=False
    ).copy()

    df_bonds = df_bonds_minus_dedup_confl

    return df_bonds, df_bonds_minus_dedup, df_bonds_minus_dedup_confl, df_exact_duplicate_bonds, df_conflicting_duplicate_bonds

def normalize_issuer_master(df_issuers):
    # Add a source-record number to identify unique rows in the raw columns
    df_issuers["source_issuer_row"] = range(1, len(df_issuers) + 1)

    # Make separate "raw" (prefixed) and "normalized" (unprefixed) columns
    # while keeping both columns in one df
    df_issuers["raw_issuer_master_id"] = df_issuers["issuer_id"]

    # Normalize ids into valid integers
    df_issuers["issuer_id"] = normalize_integer_column(df_issuers["issuer_id"])

    return df_issuers

def validate_issuer_master(df_issuers):
    # [BR-08] Issuer master IDs must be valid, populated and unique
    # Failure handling: Stop pipeline if violated
    df_issuers["is_duplicate_issuer_id"] = df_issuers.duplicated(
            subset=["raw_issuer_master_id"],
            keep=False
    )

    df_issuers["is_invalid_issuer_id"] = df_issuers["issuer_id"].isna()

    df_issuer_exceptions = df_issuers[
        df_issuers["is_duplicate_issuer_id"]
        | df_issuers["is_invalid_issuer_id"]
    ].copy()

    # Stop pipeline if there are invalid issuer records
    if len(df_issuer_exceptions):
        # Trim the df down to the columns we need for the output
        df_issuer_exceptions = df_issuer_exceptions[[
            "source_issuer_row", 
            "raw_issuer_master_id", 
            "issuer_name", 
            "country",
            "is_duplicate_issuer_id",
            "is_invalid_issuer_id"
        ]]

        # Save the invalid issuer IDs to csv
        filename_issuer_exceptions = "output/issuer_exceptions.csv"
        export_to_csv(df_issuer_exceptions, filename_issuer_exceptions)

        # Raise an error to stop the pipeline
        raise ValueError(f"Issuer master contains invalid identifiers. Full list can be found in {filename_issuer_exceptions}. Exiting...")

    return df_issuers

def enrich_bonds(df_bonds, df_issuers):
    df_enriched =  df_bonds.merge(
        df_issuers,
        on="issuer_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )

    # Identify bonds without matching issuers and store them in an exception df
    df_bonds_unmatched_issuers = df_enriched[df_enriched["_merge"] == "left_only"].copy()

    # [BR-06] Issuer ID must be populated and a valid integer
    # Failure handling: Reject violating records
    df_bonds_unmatched_issuers["bond_missing_issuer_id"] = df_bonds_unmatched_issuers["issuer_id"].isna()

    # [BR-07] Issuer ID must exist in the issuer master
    # Failure handling: Reject violating records
    df_bonds_unmatched_issuers["bond_issuer_id_not_in_master"] = (df_bonds_unmatched_issuers["issuer_id"].notna())

    df_bonds_unmatched_issuers["rejection_stage"] = "enrich_bonds"

    # Return the clean, enriched bonds with matching issuers
    df_bonds_clean = df_enriched[df_enriched["_merge"] == "both"]

    # Trim the df down to the columns we need for the output
    df_bonds_clean = df_bonds_clean[[
        "source_row",
        "id",
        "issuer_id",
        "currency",
        "price",
        "issuer_name",
        "country"
    ]]

    return df_bonds_clean, df_bonds_unmatched_issuers

def generate_bond_exceptions(
        df_bond_field_errors, 
        df_exact_duplicate_bonds, 
        df_conflicting_duplicate_bonds,  
        df_bonds_unmatched_issuers
    ):
    # Combine exceptions into one df
    df_bond_exceptions = pd.concat(
        [
            df_bond_field_errors,
            df_exact_duplicate_bonds,
            df_conflicting_duplicate_bonds,
            df_bonds_unmatched_issuers
        ],
        ignore_index=True
    )

    # Trim the df down to the columns we need for processing
    df_bond_exceptions = df_bond_exceptions[[
        "source_row",
        "raw_id",
        "raw_issuer_id",
        "raw_currency",
        "raw_price",
        "rejection_stage",
        "is_invalid_id",
        "is_invalid_currency",
        "is_invalid_price",
        "is_exact_duplicate",
        "is_conflicting_duplicate",
        "bond_missing_issuer_id",
        "bond_issuer_id_not_in_master"
    ]]

    # Fill NA/NaN values of validation Booleans with False
    for flag in error_messages:
        df_bond_exceptions[flag] = (
            df_bond_exceptions[flag]
            .astype("boolean")
            .fillna(False)
        )

    # Record human-readable rejection stage and error messages
    df_bond_exceptions["errors"] = ""

    for flag, message in error_messages.items():
        df_bond_exceptions.loc[
            df_bond_exceptions[flag], # Locate rows where that flag is true
            "errors" # Message is to be written in the "errors" column
        ] += f"{message}; "

        
    df_bond_exceptions["errors"] = df_bond_exceptions["errors"].str.removesuffix("; ")

    # Store the exceptions using our exception-report schema
    df_bond_exceptions = df_bond_exceptions[[
        "source_row",
        "raw_id",
        "raw_issuer_id",
        "raw_currency",
        "raw_price",
        "rejection_stage",
        "errors"
    ]]

    return df_bond_exceptions

def generate_analytical_summary(df_bonds_clean):
    df_analytical_summary = df_bonds_clean.groupby(
        ["country", "currency"],
        as_index=False
    ).agg(
        bond_count=("id", "size"),
        avg_price=("price", "mean")
    )

    return df_analytical_summary

def reconciliation_check(
        df_bonds, 
        df_bonds_validated,
        df_bonds_minus_dedup,
        df_bonds_minus_dedup_confl,
        df_bonds_clean, 
        df_bond_exceptions
    ):
    count_bonds_raw = df_bonds["source_row"].count()
    count_bonds_validated = df_bonds_validated["source_row"].count()
    count_bonds_minus_dedup = df_bonds_minus_dedup["source_row"].count()
    count_bonds_minus_dedup_confl = df_bonds_minus_dedup_confl["source_row"].count()
    count_bonds_accepted = df_bonds_clean["source_row"].count()
    count_bonds_exceptions = df_bond_exceptions["source_row"].count()

    # Usually handled by BR-00 at the beginning, 
    # but this is a more graceful exit than division by zero
    if (count_bonds_raw == 0):
        raise ValueError("Bond data source contains no records. Exiting...")

    percentage_accepted = round(((count_bonds_accepted / count_bonds_raw) * 100), ndigits=2)
    percentage_exceptions = round(((count_bonds_exceptions / count_bonds_raw) * 100), ndigits=2)

    print(f"Original bond source count: {count_bonds_raw}")
    print(f"After field validation: {count_bonds_validated}")
    print(f"After exact deduplication: {count_bonds_minus_dedup}")
    print(f"After conflicting-ID rejection: {count_bonds_minus_dedup_confl}")
    print(f"After issuer validation - accepted bond records: {count_bonds_accepted}")
    print(f"Number of exceptions: {count_bonds_exceptions}")
    print()
    print(f"Accepted bond records: {percentage_accepted}%")
    print(f"Rejected bond records: {percentage_exceptions}%")
    print()

    # Count-level reconciliation:
    # Source and processed record counts should match
    count_check = (
        count_bonds_raw == 
    count_bonds_accepted + 
    count_bonds_exceptions
    )

    if count_check == False:
        print(f"Count check: FAIL")
    else:
        print(f"Count check: PASS")

    # Record-level reconciliation (three checks):
    processed_rows = pd.concat(
        [
            df_bonds_clean["source_row"],
            df_bond_exceptions["source_row"]
        ],
        ignore_index=True
    )

    # All processed source-row identifiers should be unique
    uniqueness_check = processed_rows.is_unique

    if uniqueness_check == False:
        print(f"Uniqueness check: FAIL")
    else:
        print(f"Uniqueness check: PASS")

    # All source-row identifiers should have been processed
    population_check = (
        set(processed_rows) == 
    set(df_bonds["source_row"])
    )

    if population_check == False:
        print(f"Population check: FAIL")
    else:
        print(f"Population check: PASS")

    # There should be no identifiers
    # that are missing in the raw or processed population
    missing_check = (
        processed_rows.notna().all()
        and
    df_bonds["source_row"].notna().all()
    )

    if missing_check == False:
        print(f"Missing check: FAIL")
    else:
        print(f"Missing check: PASS")

    # [BR-09] Every source bond row must have an accounted-for outcome
    # Failure handling: Stop pipeline if reconciliation fails
    return count_check and uniqueness_check and population_check and missing_check

def export_to_csv(df, filename):
    # Save the df to a csv within the output folder
    df.to_csv(filename, index=False)

#------------------------------------------------------------#

def main():
    print("----------------------------------")
    print("Bond Reference Data Transformation")
    print("----------------------------------")
    print()
    # Raw filenames (hardcoded for now)
    filename_raw_bonds = "bonds.csv"
    filename_raw_issuers = "issuers.csv"

    print(f"Bond data source: {filename_raw_bonds}")
    print(f"Issuer data source: {filename_raw_issuers}")
    print()

    # [BR-00] Input files should be present and non-empty
    # Failure handling: Stop pipeline if violated
    try:
        df_bonds, df_issuers = read_source(filename_raw_bonds, filename_raw_issuers)
    except FileNotFoundError:
        raise

    if (len(df_bonds) == 0):
        raise ValueError("Bond data source contains no records. Exiting...")

    if (len(df_issuers) == 0):
        raise ValueError("Issuer data source contains no records. Exiting...")

    # Normalize bond columns
    df_bonds = normalize_bonds(df_bonds)

    # Identify invalid bond records
    df_bonds_validated, df_bond_field_errors = validate_bonds(df_bonds)

    # Identify duplicate bond records
    df_bonds_deduplicated, df_bonds_minus_dedup, df_bonds_minus_dedup_confl, df_exact_duplicate_bonds, df_conflicting_duplicate_bonds = deduplicate_bonds(df_bonds_validated)

    # Normalize and validate the issuer master
    df_issuers = normalize_issuer_master(df_issuers)
    df_issuers = validate_issuer_master(df_issuers)

    # Enrich bonds with issuer information
    df_bonds_clean, df_bonds_unmatched_issuers = enrich_bonds(df_bonds_deduplicated, df_issuers)

    # Combine and generate bond exceptions
    df_bond_exceptions = generate_bond_exceptions(
        df_bond_field_errors, 
        df_exact_duplicate_bonds, 
        df_conflicting_duplicate_bonds,
        df_bonds_unmatched_issuers
    )

    # Generate an analytical summary per country and currency
    df_analytical_summary = generate_analytical_summary(df_bonds_clean)

    # Run record reconciliation
    reconciliation_status = reconciliation_check(
        df_bonds, 
        df_bonds_validated,
        df_bonds_minus_dedup,
        df_bonds_minus_dedup_confl,
        df_bonds_clean, 
        df_bond_exceptions
    )

    if reconciliation_status == False:
        raise ValueError("Reconciliation status: FAIL. Exiting...")
    else:
        print("Reconciliation status: PASS")
        print()
        # If reconciliation passes,
        # save outputs to csv files (filenames hardcoded for now)
        filename_enriched = "output/enriched_bonds.csv"
        filename_bond_exceptions = "output/bond_exceptions.csv"
        filename_country_summary = "output/country_summary.csv"

        # Automatically create the output folder if it doesn't exist yet
        Path("output").mkdir(exist_ok=True)

        try:
            export_to_csv(df_bonds_clean, filename_enriched)
            print(f"Enriched bonds file successfully generated in {filename_enriched}")
        except Exception:
            print(f"Error in generating {filename_enriched}")
            raise

        try:
            export_to_csv(df_bond_exceptions, filename_bond_exceptions)
            print(f"Bond exceptions file successfully generated in {filename_bond_exceptions}")
        except Exception:
            print(f"Error in generating {filename_bond_exceptions}")
            raise

        try:
            export_to_csv(df_analytical_summary, filename_country_summary)
            print(f"Country summary file successfully generated in {filename_country_summary}")
        except Exception:
            print(f"Error in generating {filename_country_summary}")
            raise

    # Test: inspect the dfs
    # print(df_bond_exceptions.dtypes, end="\n\n")

#------------------------------------------------------------#

if __name__ == "__main__":
    start_time = datetime.datetime.now()
    print("Time started:", start_time, end="\n\n")
    main()
    end_time = datetime.datetime.now()
    print()
    print("Time ended:", end_time)
