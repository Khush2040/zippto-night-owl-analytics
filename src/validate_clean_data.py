import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"

orders = pd.read_csv(DATA / "orders_cleaned.csv")
delivered = pd.read_csv(DATA / "delivered_orders.csv")
refunds = pd.read_csv(DATA / "refunds.csv")
cancelled = pd.read_csv(DATA / "cancelled_orders.csv")
customers = pd.read_csv(DATA / "customers_cleaned.csv")
stores = pd.read_csv(DATA / "stores_cleaned.csv")
riders = pd.read_csv(DATA / "riders_cleaned.csv")

print("\n1. FILE COUNTS")
for name, df in [
    ("Orders", orders),
    ("Delivered", delivered),
    ("Refunds", refunds),
    ("Cancelled", cancelled),
    ("Customers", customers),
    ("Stores", stores),
    ("Riders", riders)
]:
    print(f"{name}: {len(df):,}")

print("\n2. DUPLICATE ORDER ID CHECK")
print("Duplicate IDs:", orders["order_id"].duplicated().sum())

print("\n3. STATUS CHECK")
print(orders["status"].value_counts().to_string())

print("\n4. TIMESTAMP CHECK")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
print("Missing timestamps:", orders["created_at_ist"].isna().sum())
print("Minimum IST timestamp:", orders["created_at_ist"].min())
print("Maximum IST timestamp:", orders["created_at_ist"].max())

print("\n5. DELIVERED ORDER CHECK")
print("Missing delivered minutes:", delivered["delivered_minutes"].isna().sum())
print("Non-positive GMV:", (delivered["gmv"] <= 0).sum())

print("\n6. REFUND LINK CHECK")
delivered_ids = set(delivered["order_id"])
refund_parents = set(refunds["parent_order_id"])
missing_parents = refund_parents - delivered_ids
print("Refund rows:", len(refunds))
print("Refund rows with no delivered parent:", len(missing_parents))
print("Refund GMV total:", round(refunds["gmv"].sum(), 2))

print("\n7. CITY CHECK")
for name, df in [
    ("Orders", orders),
    ("Customers", customers),
    ("Stores", stores),
    ("Riders", riders)
]:
    print(name, sorted(df["city"].dropna().unique()))

print("\n8. NIGHT FLAG CHECK")
expected_night = pd.to_datetime(orders["created_at_ist"]).dt.hour.between(0, 3)
print("Incorrect night flags:", (expected_night != orders["is_night"]).sum())

print("\nVALIDATION COMPLETED")
