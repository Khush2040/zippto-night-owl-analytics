import pandas as pd
from pathlib import Path

files = [
    "data/processed/delivered_orders.csv",
    "data/processed/customers_cleaned.csv",
    "data/processed/stores_cleaned.csv",
    "reports/store_night_cost_allocation.csv",
    "reports/experiment_group_summary.csv"
]

for file in files:
    path = Path(file)
    print("\n" + "=" * 70)
    print(file)

    if path.exists():
        df = pd.read_csv(path, nrows=5)
        print("Columns:", list(df.columns))
        print(df.head(3).to_string(index=False))
    else:
        print("FILE NOT FOUND")
