import pandas as pd
import pytest

from week03.transform import (
    normalize_bonds,
    validate_bonds,
    deduplicate_bonds,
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

# RED:
# Original normalize_bonds() has a bug which makes it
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

# GREEN:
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

# RED:
# Original reconciliation_check() reconciles by count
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

# GREEN:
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
