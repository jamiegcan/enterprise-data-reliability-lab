import pandas as pd

bonds = [
    {"id": 101, "issuer_id": 1, "currency": "USD", "price": 99.75},
    {"id": 102, "issuer_id": 1, "currency": "USD", "price": 101.20},
    {"id": 103, "issuer_id": 2, "currency": "CAD", "price": 98.50},
    {"id": 104, "issuer_id": 3, "currency": "EUR", "price": 105.00},
    {"id": 105, "issuer_id": 99, "currency": "USD", "price": 100.00},
    {"id": 106, "issuer_id": None, "currency": "CAD", "price": 97.50},
    {"id": 103, "issuer_id": 2, "currency": "CAD", "price": 98.50}
]
issuers = [
    {"issuer_id": 1, "issuer_name": "Northstar Energy", "country": "CA"},
    {"issuer_id": 2, "issuer_name": "Prairie Industries", "country": "CA"},
    {"issuer_id": 3, "issuer_name": "Meridian Holdings", "country": "DE"},
    {"issuer_id": 4, "issuer_name": "Pacific Technologies", "country": "US"}
]

df_bonds = pd.DataFrame(bonds)
df_issuers = pd.DataFrame(issuers)

# Identify and print all duplicate bond records
duplicated_bond_records = df_bonds[
    df_bonds.duplicated(
        subset=["id"],
        keep=False
    )
]

print("Duplicated bond records:\n")
print(duplicated_bond_records, end="\n\n")

# Remove exact duplicates
df_bonds_deduped = df_bonds.drop_duplicates()

# Enrich bonds with issuer information using a left join
# Enforce many-to-one cardinality and include join indicators
df_bonds_and_issuers = df_bonds_deduped.merge(
    df_issuers,
    on="issuer_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

# print(f"{df_bonds_and_issuers}\n") # test

# Identify and print bonds without matching issuers
df_bonds_without_issuers = df_bonds_and_issuers[df_bonds_and_issuers["_merge"] == "left_only"].copy()

# Stretch goal: separate unmatched bonds into two exception categories
df_bonds_without_issuers["bond_missing_issuer_id"] = df_bonds_without_issuers["issuer_id"].isna()
df_bonds_without_issuers["bond_issuer_id_not_in_master"] = (df_bonds_without_issuers["issuer_id"].notna())

print("Bonds without matching issuers:\n")
print(df_bonds_without_issuers[[
    "id",
    "issuer_id",
    "issuer_name",
    "country",
    "bond_missing_issuer_id",
    "bond_issuer_id_not_in_master"
]])
print()

# Group the successfully matched bonds by issuer country
# Calculate bond_count and avg_price
df_bonds_with_issuers = df_bonds_and_issuers[df_bonds_and_issuers["_merge"] == "both"]

df_grouped_by_issuer_country = df_bonds_with_issuers.groupby(
    "country",
    as_index=False
).agg(
    bond_count=("id", "size"),
    avg_price=("price", "mean")
)

print("Bond stats grouped by issuer country:\n")
print(df_grouped_by_issuer_country, end="\n\n")

# Print reconciliation counts
count_bonds_orig = len(df_bonds)
count_bonds_deduped = len(df_bonds_deduped)
count_bonds_with_issuers = len(df_bonds_with_issuers)
count_bonds_without_issuers = len(df_bonds_without_issuers)

print(f"Original number of bonds: {count_bonds_orig}")
print(f"Deduplicated number of bonds: {count_bonds_deduped}")
print(f"Bonds with matching issuers: {count_bonds_with_issuers}")
print(f"Bonds without matching issuers: {count_bonds_without_issuers}")

if count_bonds_deduped == count_bonds_with_issuers + count_bonds_without_issuers:
    print("Reconciliation check (deduplicated bonds = matched bonds + unmatched bonds): PASS")
else:
    print("Reconciliation check (deduplicated bonds = matched bonds + unmatched bonds): FAIL")

#----------------------------------------------------#

# Lessons below

# # Join the bond and issuer dfs
# df_joined = df_bonds.merge(
#     df_issuers,
#     on="issuer_id",
#     how="left",
#     validate="many_to_one", # cardinality check
#     indicator=True # adds a "_merge" column
# )

# print(f"{df_joined.head(7)}\n")

# # Find bonds whose issuer_id is missing in the issuer df
# # (implements a left anti-join)
# unmatched = df_joined[df_joined["_merge"] == "left_only"]
# print(f"{unmatched}\n")

# # Demonstrating missing-value joins in pandas
# left = pd.DataFrame({
#     "key": [1, None],
#     "value": ["A", "B"]
# })

# right = pd.DataFrame({
#     "key": [1, None],
#     "description": ["First", "Unknown"]
# })

# # pandas joins missing keys as if they were real keys, 
# # unlike in SQL where they are dropped
# print(f"{left.merge(right, on="key", how="inner", indicator=True)}\n")

# # Retain the missing key on the left df
# # without matching it to the missing key on the right
# right_clean = right[right["key"].notna()]

# result = left.merge(
#     right_clean,
#     on="key",
#     how="left",
#     indicator=True
# )

# print(f"{result}\n")

# # Aggregations in pandas

# # Single aggregation - equivalent to SQL:
# # SELECT currency, COUNT(*) AS bond_count
# # FROM bonds
# # GROUP BY currency;
# print(f"{df_bonds.groupby("currency").size()}\n")

# # Multiple aggregation - equivalent to SQL:
# # SELECT
# # currency,
# # COUNT() AS bond_count,
# # AVG(price) AS avg_price,
# # MIN(price) AS min_price,
# # MAX(price) AS max_price
# # FROM bonds
# # GROUP BY currency;
# summary = df_bonds.groupby(
#     "currency",
#     as_index=False
#     # Named aggregation:
#     # output_column=("source_column", "aggregation")
# ).agg(
#     bond_count=("id", "size"),
#     avg_price=("price", "mean"),
#     min_price=("price", "min"),
#     max_price=("price", "max")
# )

# print(f"{summary}\n")

# # By default, SQL includes null values in aggregations.
# # Use dropna=False to replicate this in pandas
# print(f"{df_bonds.groupby("issuer_id", dropna=False).size()}\n")

# # Duplicate detection in pandas
# duplicates = df_bonds[
#     df_bonds.duplicated(
#         subset=["id"],
#         keep=False
#     )
# ]

# print(f"{duplicates}\n")

# # Remove duplicates

# df_clean = df_bonds.drop_duplicates(
#     subset=["id"],
#     keep="first"
# )
# # without parameters, drop_duplicates() drops exact
# # column-per-column duplicate rows and keeps the first occurrence

# print(f"{df_clean}\n")
