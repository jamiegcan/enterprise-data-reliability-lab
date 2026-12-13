import pandas as pd
from pandas.testing import assert_frame_equal
from pathlib import Path
import pytest

from week03.transform import (
    normalize_bonds,
    validate_bonds,
    deduplicate_bonds,
    normalize_issuer_master,
    validate_issuer_master,
    enrich_bonds,
    generate_analytical_summary,
    reconciliation_check
)

######################
### Demo functions ###
######################

def test_normalize_valid_bond():
    # Arrange
    raw_bonds = pd.DataFrame([
        {
            "id": "101",
            "issuer_id": "1",
            "currency": "USD",
            "price": "99.75"
        }
    ])

    # Act
    normalized = normalize_bonds(raw_bonds)

    # Assert
    assert normalized.loc[0, "id"] == 101
    assert normalized.loc[0, "issuer_id"] == 1
    assert normalized.loc[0, "currency"] == "USD"
    assert normalized.loc[0, "price"] == 99.75

def test_normalize_preserves_raw_id():
    # Arrange
    raw_bonds = pd.DataFrame([
        {
            "id": "ABC",
            "issuer_id": "1",
            "currency": "USD",
            "price": "99.75"
        }
    ])

    # Act
    normalized = normalize_bonds(raw_bonds)

    # Assert
    assert normalized.loc[0, "raw_id"] == "ABC"
    assert pd.isna(normalized.loc[0, "id"])

def test_validate_rejects_negative_price():
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "USD",
            "price": -5.0
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert
    assert len(accepted) == 0
    assert len(rejected) == 1
    assert rejected.iloc[0]["is_invalid_price"]

#######################################
### Demo temporary test directories ###
#######################################

def test_write_sample_file(tmp_path):
    filename = tmp_path / "sample.txt"

    filename.write_text("Hello", encoding="utf-8")

    assert filename.exists()
    assert filename.read_text(encoding="utf-8") == "Hello"

def test_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    Path("output").mkdir()

    assert (tmp_path / "output").exists()

##############################################
### Independent exercises                  ###
### (with improvements added after review) ###
##############################################

# TC-01 - BR-02
def test_validate_rejects_unsupported_currency():
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "XYZ",
            "price": 99.75
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert: bond should be rejected
    assert len(accepted) == 0
    assert len(rejected) == 1
    # bond should be rejected for this reason alone
    assert rejected.iloc[0]["is_invalid_currency"]
    # while its other attributes should be valid
    assert not rejected.iloc[0]["is_invalid_id"]
    assert not rejected.iloc[0]["is_invalid_price"]

# TC-02 - BR-03
def test_validate_rejects_infinite_price():
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "USD",
            "price": float("inf")
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert: bond should be rejected
    assert len(accepted) == 0
    assert len(rejected) == 1
    # bond should be rejected for this reason alone
    assert rejected.iloc[0]["is_invalid_price"]
    # while its other attributes should be valid
    assert not rejected.iloc[0]["is_invalid_id"]
    assert not rejected.iloc[0]["is_invalid_currency"]

# TC-03 - Multiple violations
def test_validate_multiple_violations():
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "XYZ",
            "price": -5.0
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert: bond should be rejected
    assert len(accepted) == 0
    assert len(rejected) == 1
    # bond should be rejected for these reasons alone
    assert rejected.iloc[0]["is_invalid_currency"]
    assert rejected.iloc[0]["is_invalid_price"]
    # while its other attribute should be valid
    assert not rejected.iloc[0]["is_invalid_id"]

# TC-04 - Valid record
def test_validate_accepts_valid_bond():
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "CAD",
            "price": 98.50
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert: bond should be accepted
    assert len(accepted) == 1
    assert len(rejected) == 0
    # the accepted record should itself be valid
    assert accepted.iloc[0]["id"] == 101
    assert not accepted.iloc[0]["is_invalid_bond"]

###########################
### Parametrized tests ###
###########################

@pytest.mark.parametrize(
    "price, expected_invalid",
    [
        (99.75, False),
        (0.01, False),
        (0.0, True),
        (-5.0, True),
        (float("inf"), True),
        (float("-inf"), True),
        (float("nan"), True)
    ],
    ids=[
        "positive",
        "small-positive",
        "zero",
        "negative",
        "positive-infinity",
        "negative-infinity",
        "missing"
    ]
)
def test_validate_price(price, expected_invalid):
    # Arrange
    bonds = pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "USD",
            "price": price
        }
    ])

    # Act
    accepted, rejected = validate_bonds(bonds)

    # Assert
    assert len(rejected) == int(expected_invalid)
    assert len(accepted) == int(not expected_invalid)

    if expected_invalid:
        assert rejected.iloc[0]["is_invalid_price"]
    else:
        assert not accepted.iloc[0]["is_invalid_price"]

###################################
### Testing expected exceptions ###
###################################

# Basic example
def test_invalid_integer_conversion():
    with pytest.raises(ValueError, match="invalid literal"):
        int("ABC")

def test_reconciliation_rejects_empty_source():
    # Arrange
    empty = pd.DataFrame({"source_row": []})

    # Act and Assert
    with pytest.raises(
        ValueError,
        match="Bond data source contains no records"
    ):
        reconciliation_check(
            empty,
            empty,
            empty,
            empty,
            empty,
            empty
        )

##########################
### Regression testing ###
##########################

# Original `normalize_bonds()` had a bug which makes it
# unable to normalize fractional IDs, throwing an error.
# This test should fail expectedly while the bug is present.
def test_normalize_rejects_fractional_id():
    # Arrange
    raw_bonds = pd.DataFrame([
        {
            "id": "101.5",
            "issuer_id": "1",
            "currency": "USD",
            "price": "99.75"
        }
    ])

    # Act
    normalized = normalize_bonds(raw_bonds)

    # Assert
    assert pd.isna(normalized.loc[0, "id"])
    assert normalized.loc[0, "raw_id"] == "101.5"

# Create parametrized test for multiple non-integer IDs
# (not just fractional)
@pytest.mark.parametrize(
    "raw_id, expected_id",
    [
        ("101", 101),
        ("101.0", 101),
        ("ABC", None),
        ("", None),
        ("101.5", None),
        ("inf", None),
        ("-inf", None),
        ("0", 0) 
        # Under our current business requirements,
        # zero is an acceptable integer identifier
        # because we haven't established a rule
        # requiring positive IDs.
    ]
)
def test_normalize_integer_id(raw_id, expected_id):
    # Arrange
    raw_bonds = pd.DataFrame([
        {
            "id": raw_id,
            "issuer_id": "1",
            "currency": "USD",
            "price": "99.75"
        }
    ])

    # Act
    normalized = normalize_bonds(raw_bonds)

    # Assert
    # Check that raw_id is preserved.
    assert normalized.loc[0, "raw_id"] == raw_id

    # If expected_id is None,
    # verify that the normalized ID is missing.
    if expected_id is None:
        assert pd.isna(normalized.loc[0, "id"])
    # Otherwise, verify the expected integer.
    else:
        assert normalized.loc[0, "id"] == expected_id

# Original `reconciliation_check()` reconciled by count
# but not by record. One record could be lost and another
# duplicated, so the count reconciles but the records do not.
# This test should fail expectedly while the bug is present.
def test_reconciliation_detects_lost_and_duplicated_rows():
    # Arrange
    original = pd.DataFrame({
        "source_row": [1, 2, 3, 4]
    })

    accepted = pd.DataFrame({
        "source_row": [1, 2]
    })

    exceptions = pd.DataFrame({
        "source_row": [4, 4]
    })

    # Act
    result = reconciliation_check(
        original,
        original,
        original,
        original,
        accepted,
        exceptions
    )

    # Assert
    assert not result

# Create parametrized test for a mix of record statuses.
# Bug fix should be able to handle lost-and-duplicated
# as well as unexpected records.
@pytest.mark.parametrize(
    "accepted_rows, exception_rows, expected_status",
    [
        ([1, 2, 3], [4], True),
        ([1, 2], [4], False),
        ([1, 2, 3, 3], [4], False),
        ([1, 2], [4, 4], False),
        ([1, 2, 99], [4], False),
        ([1 ,2, 3], [None], False),
        ([1, 2, 3, 4, None], [], False),
        ([1, 2, 3, 4], [], True),
        ([], [1 ,2, 3, 4], True),
        ([1, 2, 3], [3], False)
    ],
    ids=[
        "correct",
        "lost-record",
        "duplicated-record",
        "lost-and-duplicated",
        "unexpected-record",
        "missing-exception-record",
        "extra-missing-record",
        "all-records-accepted",
        "all-records-rejected",
        "record-both-accepted-rejected"
    ]
)
def test_reconciliation(
    accepted_rows,
    exception_rows,
    expected_status
):
    # Arrange
    original = pd.DataFrame({
        "source_row": [1, 2, 3, 4]
    })

    # Construct accepted and exception DataFrames.
    accepted = pd.DataFrame({
        "source_row": accepted_rows
    })

    exceptions = pd.DataFrame({
        "source_row": exception_rows
    })

    # Act: Call reconciliation_check().
    result = reconciliation_check(
        original,
        original,
        original,
        original,
        accepted,
        exceptions
    )

    # Assert: Compare actual and expected status.
    assert result == expected_status

################
### Fixtures ###
################

# A fixture defines how to prepare test data.
@pytest.fixture
def valid_bonds():
    return pd.DataFrame([
        {
            "id": 101,
            "issuer_id": 1,
            "currency": "USD",
            "price": 99.75
        },
        {
            "id": 102,
            "issuer_id": 1,
            "currency": "USD",
            "price": 101.20
        }
    ])

@pytest.fixture
def valid_issuers():
    return pd.DataFrame([
        {
            "issuer_id": 1,
            "issuer_name": "Northstar Energy",
            "country": "CA"
        },
        {
            "issuer_id": 2,
            "issuer_name": "Prairie Industries",
            "country": "CA"
        },
        {
            "issuer_id": 3,
            "issuer_name": "Meridian Holdings",
            "country": "DE"
        }
    ])

# pytest then resolves the fixture requested by a test.
# Default fixture scope is "function":
# a fixture is evaluated separately
# for each test that requests it.
def test_validate_accepts_all_valid_bonds(valid_bonds):
    # Act
    accepted, rejected = validate_bonds(valid_bonds)

    # Assert
    assert len(accepted) == 2
    assert len(rejected) == 0

def test_enrich_all_valid_bonds(valid_bonds, valid_issuers):
    # Act
    normalized_bonds = normalize_bonds(valid_bonds)
    enriched_bonds, bonds_without_issuers = enrich_bonds(normalized_bonds, valid_issuers)

    # Assert
    assert len(enriched_bonds) == 2
    assert len(bonds_without_issuers) == 0

##########################
### Testing DataFrames ###
##########################

def test_equal_dataframes():
    actual = pd.DataFrame({
        "id": [101, 102],
        "currency": ["USD", "CAD"]
    })

    expected = pd.DataFrame({
        "id": [101, 102],
        "currency": ["USD", "CAD"]
    })

    assert_frame_equal(actual, expected)

# def test_different_dataframes():
#     actual = pd.DataFrame({
#         "id": [101, 102],
#         "currency": ["USD", "CAD"]
#     })

#     expected = pd.DataFrame({
#         "id": [101, 102],
#         "currency": ["USD", "EUR"]
#     })

#     # Raises an AssertionError
#     assert_frame_equal(actual, expected)

########################################
### Independent transformation tests ###
########################################

# [BR-04] Exact duplicate records must not be delivered twice
# [BR-05] Conflicting records sharing a bond ID must not be resolved arbitrarily
def test_deduplicate_bonds():
    # Arrange
    bonds = pd.DataFrame([
        {
            "source_row": 1, 
            "id": 101, 
            "issuer_id": 1,
            "currency": "USD", 
            "price": 99.75
        },
        {
            "source_row": 2, 
            "id": 101, 
            "issuer_id": 1,
            "currency": "USD", 
            "price": 99.75
        },
        {
            "source_row": 3, 
            "id": 102, 
            "issuer_id": 1,
            "currency": "USD", 
            "price": 100.00
        },
        {
            "source_row": 4, 
            "id": 102, 
            "issuer_id": 1,
            "currency": "USD", 
            "price": 105.00
        },
        {
            "source_row": 5, 
            "id": 103, 
            "issuer_id": 2,
            "currency": "CAD", 
            "price": 98.50
        }
    ])

    # Act
    clean, _, _, exact, conflicting = deduplicate_bonds(bonds)

    # Assert counts
    assert len(clean) == 2
    assert len(exact) == 1
    assert len(conflicting) == 2

    # Assert: source_row 1 and 5 should be accepted
    assert set(clean["source_row"]) == {1, 5}
    assert not clean["is_exact_duplicate"].any()
    assert not clean["is_conflicting_duplicate"].any()
    # The clean df will not have a rejection_stage column
    # because it is appended in the exact dupe & conflicting dfs
    with pytest.raises(KeyError, match="rejection_stage"):
        assert clean["rejection_stage"].isna().all()

    # Assert: source_row 2 should be an exact duplicate
    assert set(exact["source_row"]) == {2}
    assert exact["is_exact_duplicate"].sum() == 1
    assert exact["rejection_stage"].isin(["deduplicate_bonds"]).all()
    # The exact dupe df will not have an is_conflicting_duplicate column
    # because it is appended in the conflicting df
    with pytest.raises(KeyError, match="is_conflicting_duplicate"):
        assert not exact["is_conflicting_duplicate"].any()

    # Assert: source_row 3 and 4 should be conflicting duplicates
    assert set(conflicting["source_row"]) == {3, 4}
    assert not conflicting["is_exact_duplicate"].any()
    assert conflicting["is_conflicting_duplicate"].sum() == 2
    assert conflicting["rejection_stage"].isin(["deduplicate_bonds"]).all()

# [BR-06] Issuer ID must be populated and a valid integer
# [BR-07] Issuer ID must exist in the issuer master
def test_enrich_classifies_unmatched_issuers(valid_issuers):
    # Arrange
    bonds = pd.DataFrame([
        {
            "source_row": 1, 
            "id": 101, 
            "issuer_id": 1,
            "currency": "USD", 
            "price": 99.75
        },
        {
            "source_row": 2, 
            "id": 102, 
            "issuer_id": 99,
            "currency": "USD", 
            "price": 105.00
        },
        {
            "source_row": 3, 
            "id": 103, 
            "issuer_id": None,
            "currency": "CAD", 
            "price": 98.50
        }
    ])

    # Act
    enriched_bonds, bonds_without_issuers = enrich_bonds(bonds, valid_issuers)

    # Assert counts
    assert len(enriched_bonds) == 1
    assert len(bonds_without_issuers) == 2

    # Assert that only these two bonds are missing their issuers
    assert set(bonds_without_issuers["id"]) == {102, 103}

    # Assert: source_row 1 has a valid issuer_id

    # confirm bond identity
    assert enriched_bonds.iloc[0]["id"] == 101
    # confirm issuer identity
    assert enriched_bonds.iloc[0]["issuer_id"] == 1
    assert enriched_bonds.iloc[0]["issuer_name"] == "Northstar Energy"
    assert enriched_bonds.iloc[0]["country"] == "CA"
    # The enriched df will not have these error columns
    # because they are appended in the bonds_without_issuers df
    with pytest.raises(KeyError, match="bond_missing_issuer_id"):
        assert not enriched_bonds["bond_missing_issuer_id"].any()
    with pytest.raises(KeyError, match="bond_issuer_id_not_in_master"):
        assert not enriched_bonds["bond_issuer_id_not_in_master"].any()

    # Assert: source_row 2's issuer_id exists
    # but is missing in the issuer master

    # confirm bond identity
    assert bonds_without_issuers.iloc[0]["id"] == 102
    # confirm issuer identity
    assert bonds_without_issuers.iloc[0]["issuer_id"] == 99
    assert pd.isna(bonds_without_issuers.iloc[0]["issuer_name"])
    assert pd.isna(bonds_without_issuers.iloc[0]["country"])
    # confirm error columns
    assert not bonds_without_issuers.iloc[0]["bond_missing_issuer_id"]
    assert bonds_without_issuers.iloc[0]["bond_issuer_id_not_in_master"]

    # Assert: source_row 3's issuer_id does not exist

    # confirm bond identity
    assert bonds_without_issuers.iloc[1]["id"] == 103
    # confirm issuer identity
    assert pd.isna(bonds_without_issuers.iloc[1]["issuer_id"])
    assert pd.isna(bonds_without_issuers.iloc[1]["issuer_name"])
    assert pd.isna(bonds_without_issuers.iloc[1]["country"])
    # confirm error columns
    assert bonds_without_issuers.iloc[1]["bond_missing_issuer_id"]
    assert not bonds_without_issuers.iloc[1]["bond_issuer_id_not_in_master"]

def test_generate_analytical_summary():
    # Arrange
    bonds = pd.DataFrame([
        {"id": 101, "country": "CA", "currency": "USD", "price": 100.0},
        {"id": 102, "country": "CA", "currency": "USD", "price": 102.0},
        {"id": 103, "country": "CA", "currency": "CAD", "price": 98.0},
        {"id": 104, "country": "DE", "currency": "EUR", "price": 105.0}
    ])

    expected = pd.DataFrame([
        {"country": "CA", "currency": "CAD", "bond_count": 1, "avg_price": 98.0},
        {"country": "CA", "currency": "USD", "bond_count": 2, "avg_price": 101.0},
        {"country": "DE", "currency": "EUR", "bond_count": 1, "avg_price": 105.0}
    ])

    # Act
    actual = generate_analytical_summary(bonds)

    # Assert
    assert_frame_equal(actual, expected)

# `normalize_issuer_master()` identified duplicates
# based on the raw issuer ID, but two raw issuer IDs
# can be unique in themselves but normalize to the
# same issuer ID, creating a duplicate. Sample:
# | Raw issuer ID | Normalized issuer ID |
# | ------------- | -------------------- |
# | "1" | 1 |
# | "01" | 1 |
# This test should fail expectedly while the bug is present.
def test_issuer_master_rejects_normalized_key_collision(
    tmp_path,
    monkeypatch
):
    # Arrange
    monkeypatch.chdir(tmp_path)
    (tmp_path / "output").mkdir()

    issuers = pd.DataFrame([
        {
            "issuer_id": "1",
            "issuer_name": "Northstar Energy",
            "country": "CA"
        },
        {
            "issuer_id": "01",
            "issuer_name": "Northstar Energy Alternate",
            "country": "CA"
        }
    ])

    normalized = normalize_issuer_master(issuers)

    # Act and Assert
    with pytest.raises(
        ValueError,
        match="Issuer master contains invalid identifiers"
    ):
        validate_issuer_master(normalized)

    # TODO: Verify that the issuer exception CSV exists.

    # TODO: Read the exception CSV and verify
    # that both source rows are reported.

# An error would occur when an invalid issuer master
# is detected before `main()` creates the output directory.
# This test should fail expectedly while the bug is present.
def test_issuer_exceptions_export_without_output_directory(
    tmp_path,
    monkeypatch
):
    # Arrange
    monkeypatch.chdir(tmp_path)

    issuers = pd.DataFrame([
        {
            "issuer_id": "ABC",
            "issuer_name": "Invalid Issuer",
            "country": "CA"
        }
    ])

    normalized = normalize_issuer_master(issuers)

    assert not (tmp_path / "output").exists()

    # Act and Assert
    with pytest.raises(
        ValueError,
        match="Issuer master contains invalid identifiers"
    ):
        validate_issuer_master(normalized)

    # TODO: Verify that output/issuer_exceptions.csv exists.

    # TODO: Verify that the report contains the invalid issuer.
