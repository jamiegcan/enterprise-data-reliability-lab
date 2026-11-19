raw_bonds = [
    {"id": "101", "currency": "USD", "price": "99.75"},
    {"id": "102", "currency": "", "price": "101.20"},
    {"id": "103", "currency": "CAD", "price": "-5"},
    {"id": "104", "currency": "EUR", "price": "98.50"},
    {"id": "105", "currency": "XYZ", "price": "N/A"}
]

def normalize_bond(bond):

    # Convert ID to int
    try:
        normalized_id = int(bond["id"])
    except (ValueError, TypeError):
        normalized_id = None

    # Convert blank currency to None
    normalized_currency = bond["currency"] or None

    # Convert price to float
    try:
        normalized_price = float(bond["price"])
    # Handle invalid price values
    except (ValueError, TypeError):
        normalized_price = None

    # Return a new dictionary with the normalized values
    return {
        "id": normalized_id,
        "currency": normalized_currency,
        "price": normalized_price
    }

normalized_bonds = []

for bond in raw_bonds:
    normalized_bond = normalize_bond(bond)
    normalized_bonds.append(normalized_bond)
    
for bond in normalized_bonds:
    print(bond)
