import pandas as pd

from week03.transform import (
    normalize_bonds,
    validate_bonds,
    deduplicate_bonds
)

# Demo functions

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

# Independent exercises (with improvements added after review)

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

# Regression testing

# Original normalize_bonds() should cause this test to fail expectedly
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
