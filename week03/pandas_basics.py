import pandas as pd

bonds = [
    {"id": 101, "currency": "USD", "price": 99.75},
    {"id": 102, "currency": None, "price": 101.20},
    {"id": 103, "currency": "CAD", "price": -5},
    {"id": 104, "currency": "EUR", "price": 98.50},
    {"id": 105, "currency": "XYZ", "price": 100}
]

df = pd.DataFrame(bonds)

# Create a column `is_valid_currency` that identifies USD, CAD and EUR as supported.
df["is_valid_currency"] = df["currency"].isin(["USD", "CAD", "EUR"])

# Create a column `is_valid_price` that checks whether the price is greater than zero.
df["is_valid_price"] = df["price"] > 0

# Create a column `is_valid_bond` that is `True` only when both conditions are satisfied.
df["is_valid_bond"] = df["is_valid_currency"] & df["is_valid_price"]

# Print only the invalid records, showing `id`, `currency` and `price`.
invalid_bonds = df[~df["is_valid_bond"]]
invalid_bonds_count = len(invalid_bonds)

print(f"Number of invalid bonds: {invalid_bonds_count}\n")
print("List of invalid bonds:\n")
print(invalid_bonds[["id", "currency", "price"]])

# Print the total number of valid bonds.
valid_bonds_count = len(df) - invalid_bonds_count
print(f"\nNumber of valid bonds: {valid_bonds_count}")
