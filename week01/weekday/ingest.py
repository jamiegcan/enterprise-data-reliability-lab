import csv

with open("bonds.csv", "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    print(reader)

    for bond in reader:
        print(bond)