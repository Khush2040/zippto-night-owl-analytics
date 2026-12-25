import pandas as pd
from pathlib import Path

DATA = Path("data/raw")
orders = pd.read_csv(DATA / "orders.csv")
stores = pd.read_csv(DATA / "stores.csv")

print("\n" + "=" * 65)
print("1. ORDER STATUS DISTRIBUTION")
print("=" * 65)
print(orders["status"].value_counts(dropna=False).to_string())

print("\n" + "=" * 65)
print("2. CITY SPELLINGS")
print("=" * 65)
print(orders["city"].value_counts(dropna=False).to_string())

print("\n" + "=" * 65)
print("3. SOURCE SYSTEM DISTRIBUTION")
print("=" * 65)
print(orders["source_system"].value_counts(dropna=False).to_string())

print("\n" + "=" * 65)
print("4. TIMESTAMP FORMATS BY SOURCE")
print("=" * 65)
for source, group in orders.groupby("source_system"):
    print(f"\n{source}:")
    print(group["created_at"].head(5).to_string(index=False))
    utc_count = group["created_at"].astype(str).str.endswith("Z").sum()
    print("Timestamps ending in Z:", utc_count)

print("\n" + "=" * 65)
print("5. DUPLICATE ANALYSIS")
print("=" * 65)
print("Exact duplicate rows:", orders.duplicated().sum())
print("Rows with repeated order IDs:", orders["order_id"].duplicated(keep=False).sum())
print("Extra rows from repeated order IDs:", orders["order_id"].duplicated().sum())
print("Unique repeated order IDs:", orders.loc[orders["order_id"].duplicated(keep=False), "order_id"].nunique())

print("\nRepeated order ID samples:")
duplicate_ids = orders.loc[
    orders["order_id"].duplicated(keep=False)
].sort_values("order_id")
print(duplicate_ids.head(12).to_string(index=False))

print("\n" + "=" * 65)
print("6. TEST ORDER ANALYSIS")
print("=" * 65)
print(orders["is_test"].value_counts(dropna=False).to_string())

print("\n" + "=" * 65)
print("7. REFUND AND NEGATIVE GMV ANALYSIS")
print("=" * 65)
print("Negative GMV rows:", (orders["gmv"] < 0).sum())
print("Refunded status rows:", (orders["status"] == "REFUNDED").sum())
print("\nRefund samples:")
print(
    orders.loc[
        (orders["status"] == "REFUNDED") | (orders["gmv"] < 0)
    ].head(10).to_string(index=False)
)

print("\n" + "=" * 65)
print("8. DELIVERY DATA")
print("=" * 65)
print("Missing delivered minutes:", orders["delivered_minutes"].isna().sum())
print("Missing promised minutes:", orders["promised_minutes"].isna().sum())
print("Delivered status with missing delivery time:",
      orders.loc[
          (orders["status"] == "DELIVERED") &
          (orders["delivered_minutes"].isna())
      ].shape[0])

print("\n" + "=" * 65)
print("9. DATE RANGE")
print("=" * 65)
print("Earliest raw timestamp:", orders["created_at"].min())
print("Latest raw timestamp:", orders["created_at"].max())

print("\n" + "=" * 65)
print("10. STORE ANALYSIS")
print("=" * 65)
print(stores.to_string(index=False))
print("\nNight-enabled stores by city:")
print(
    stores.loc[stores["night_enabled"]]
    .groupby("city")["store_id"]
    .count()
    .to_string()
)

print("\n" + "=" * 65)
print("11. RIDER COST TABLE")
print("=" * 65)
costs = pd.read_csv(DATA / "cost_rider_by_hour.csv")
print(costs.to_string(index=False))

print("\n" + "=" * 65)
print("DATA QUALITY INVESTIGATION COMPLETED")
print("=" * 65)
