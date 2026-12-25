import pandas as pd
from pathlib import Path

orders = pd.read_csv(Path("data/raw") / "orders.csv")

orders["created_at_ist"] = pd.Series(
    pd.NaT, index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

orders.loc[app_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[app_mask, "created_at"],
        format="mixed"
    ).dt.tz_localize("Asia/Kolkata")
)

orders.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        format="mixed",
        utc=True
    ).dt.tz_convert("Asia/Kolkata")
)

duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

print("\n1. DUPLICATE TIMESTAMP MATCHING AFTER CORRECTION")
timestamp_counts = duplicates.groupby("order_id")[
    "created_at_ist"
].nunique(dropna=False)
print(timestamp_counts.value_counts().to_string())

print("\n2. CHECK BUSINESS FIELD CONSISTENCY")
excluded = [
    "order_id", "city", "source_system",
    "created_at", "created_at_ist"
]
check_columns = [
    col for col in orders.columns if col not in excluded
]

consistency = duplicates.groupby("order_id")[
    check_columns
].nunique(dropna=False)

consistent = consistency.le(1).all(axis=1)

print("Fully matching duplicate groups:", consistent.sum())
print("Groups with business-field differences:", (~consistent).sum())

print("\n3. DIFFERENCES BY COLUMN")
print(
    consistency.gt(1).sum()
    .sort_values(ascending=False)
    .to_string()
)

print("\n4. SAMPLE GROUPS WITH DIFFERENCES")
problem_ids = consistency.index[~consistent][:5]

for order_id in problem_ids:
    print("\nOrder ID:", order_id)
    print(
        duplicates[duplicates["order_id"] == order_id][
            ["order_id", "source_system", "created_at",
             "created_at_ist"] + check_columns
        ].to_string(index=False)
    )

print("\n5. DUPLICATE SOURCE COMBINATIONS")
print(
    duplicates.groupby("order_id")["source_system"].agg(
        lambda x: " + ".join(sorted(x))
    ).value_counts().to_string()
)

print("\nVALIDATION COMPLETED")
