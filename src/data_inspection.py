import pandas as pd
import json
from pathlib import Path

DATA_DIR = Path("data/raw")

files = {
    "orders": "orders.csv",
    "customers": "customers.csv",
    "riders": "riders.csv",
    "stores": "stores.csv",
    "experiment_assignment": "experiment_assignment.csv",
    "cost_rider_by_hour": "cost_rider_by_hour.csv"
}

for name, filename in files.items():
    print("\n" + "=" * 70)
    print(f"DATASET: {name.upper()}")
    print("=" * 70)

    df = pd.read_csv(DATA_DIR / filename)

    print("\nRows:", len(df))
    print("Columns:", len(df.columns))
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nSample records:")
    print(df.head(3).to_string(index=False))

with open(DATA_DIR / "cost_sheet.json", encoding="utf-8") as file:
    cost_data = json.load(file)

print("\n" + "=" * 70)
print("COST SHEET")
print("=" * 70)
print(json.dumps(cost_data, indent=4))
