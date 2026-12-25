import pandas as pd
from pathlib import Path

orders = pd.read_csv(Path("data/raw") / "orders.csv")

orders["parsed_time"] = pd.to_datetime(
    orders["created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

orders["created_at_ist"] = orders["parsed_time"].dt.tz_convert(
    "Asia/Kolkata"
)

print("\n1. TIMESTAMP PARSING")
print("Unparseable:", orders["parsed_time"].isna().sum())
print("Successfully parsed:", orders["parsed_time"].notna().sum())

print("\n2. TIMESTAMP CONVERSION EXAMPLES")
print(
    orders.groupby("source_system")[
        ["created_at", "created_at_ist"]
    ].head(3).to_string(index=False)
)

print("\n3. DUPLICATE TIMESTAMP COMPARISON")
duplicates = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

for order_id, group in duplicates.groupby("order_id"):
    if len(group) == 2:
        times = group["created_at_ist"].tolist()
        difference = abs((times[0] - times[1]).total_seconds())
        print(
            order_id,
            "Sources:", group["source_system"].tolist(),
            "Difference in seconds:", difference,
            "Same IST timestamp:", difference == 0
        )
        if order_id >= "O0000802":
            break

print("\n4. DUPLICATE TIMESTAMP MATCH SUMMARY")
timestamp_counts = duplicates.groupby("order_id")[
    "created_at_ist"
].nunique(dropna=False)
print(timestamp_counts.value_counts().to_string())

print("\n5. REFUND LINKAGE")
refunds = orders[orders["status"] == "REFUNDED"].copy()
refunds["parent_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)
delivered_ids = set(
    orders.loc[orders["status"] == "DELIVERED", "order_id"]
)
print("Refund rows:", len(refunds))
print("Matching delivered IDs:",
      refunds["parent_order_id"].isin(delivered_ids).sum())
print("No matching delivered ID:",
      (~refunds["parent_order_id"].isin(delivered_ids)).sum())

print("\nAUDIT COMPLETED")
