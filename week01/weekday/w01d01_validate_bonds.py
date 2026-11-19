def validate_bond(bond):
    errors = []

    if bond["id"] is None:
        errors.append("Missing instrument ID")

    if bond["currency"] not in ["USD", "CAD", "EUR"]:
        errors.append("Unsupported currency")

    if bond["price"] is None or bond["price"] <= 0:
        errors.append("Invalid price")

    return errors

# ---------- #

bonds = [
    {"id": 101, "currency": "USD", "price": 99.75},
    {"id": 102, "currency": None, "price": 101.20},
    {"id": 103, "currency": "CAD", "price": -5},
    {"id": 104, "currency": "EUR", "price": 98.50},
    {"id": 105, "currency": "XYZ", "price": 100}
]

valid_bonds = len(bonds)

print("Bonds with errors:")

for bond in bonds:
    errors = validate_bond(bond)

    if errors:
        print(f"ID: {bond["id"]}, Errors: {errors}")
        valid_bonds = valid_bonds - 1

print(f"Number of valid bonds: {valid_bonds}")
