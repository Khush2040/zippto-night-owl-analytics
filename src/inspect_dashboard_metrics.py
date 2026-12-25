import pandas as pd
import json

files = [
    "data/raw/experiment_assignment.csv",
    "reports/business_answers.json",
    "reports/night_day_contribution_margin.csv",
    "reports/night_contribution_by_city.csv",
    "reports/refund_rate_by_band.csv"
]

for file in files:
    print("\n" + "=" * 70)
    print(file)

    if file.endswith(".csv"):
        df = pd.read_csv(file, nrows=5)
        print("Columns:", list(df.columns))
        print(df.to_string(index=False))
    else:
        with open(file, encoding="utf-8") as f:
            print(json.dumps(json.load(f), indent=2))
