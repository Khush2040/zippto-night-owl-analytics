import pandas as pd
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUT = BASE / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

print("Loading raw datasets...")
orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_csv(RAW / "customers.csv")
stores = pd.read_csv(RAW / "stores.csv")
riders = pd.read_csv(RAW / "riders.csv")

raw_rows = len(orders)
raw_exact_duplicates = int(orders.duplicated().sum())
raw_repeated_ids = int(orders["order_id"].duplicated().sum())
raw_duplicate_groups = int(orders.loc[
    orders["order_id"].duplicated(keep=False), "order_id"
].nunique())
raw_utc_rows = int(orders["source_system"].eq("legacy_pos").sum())
raw_test_rows = int(orders["is_test"].sum())
raw_refund_rows = int(orders["status"].eq("REFUNDED").sum())

print("\n1. CONVERTING TIMESTAMPS TO IST")

orders["created_at_ist"] = pd.NaT

app_mask = orders["source_system"].eq("app")
legacy_mask = orders["source_system"].eq("legacy_pos")

orders.loc[app_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[app_mask, "created_at"],
        format="mixed"
    ).dt.tz_localize("Asia/Kolkata").dt.tz_localize(None)
)

orders.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        format="mixed",
        utc=True
    ).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
)

if orders["created_at_ist"].isna().any():
    raise ValueError("Some timestamps could not be converted.")

print("All timestamps converted successfully.")
print("IST date range:", orders["created_at_ist"].min(), "to", orders["created_at_ist"].max())

print("\n2. STANDARDIZING CITY NAMES")

city_mapping = {
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

orders["city"] = (
    orders["city"].astype(str).str.strip().str.lower().map(city_mapping)
)

if orders["city"].isna().any():
    raise ValueError("Unmapped city values found in orders.")

for df in [customers, stores, riders]:
    df["city"] = (
        df["city"].astype(str).str.strip().str.lower().map(city_mapping)
    )
    if df["city"].isna().any():
        raise ValueError("Unmapped city values found in a dimension dataset.")

print("City names standardized.")

print("\n3. REMOVING VERIFIED DUPLICATE ORDER IDS")

orders = orders.sort_values(
    by=["order_id", "source_system"],
    key=lambda col: col.map({"app": 0, "legacy_pos": 1})
    if col.name == "source_system" else col
)

orders = orders.drop_duplicates(subset="order_id", keep="first").copy()

after_dedup_rows = len(orders)
print("Rows before deduplication:", raw_rows)
print("Rows after deduplication:", after_dedup_rows)
print("Duplicate rows removed:", raw_rows - after_dedup_rows)

print("\n4. REMOVING TEST ORDERS")

orders["is_test"] = orders["is_test"].astype(bool)
orders = orders.loc[~orders["is_test"]].copy()

after_test_rows = len(orders)
print("Test orders removed after deduplication:", after_dedup_rows - after_test_rows)

print("\n5. CREATING ANALYSIS COLUMNS")

orders["hour_ist"] = orders["created_at_ist"].dt.hour
orders["order_date_ist"] = orders["created_at_ist"].dt.strftime("%Y-%m-%d")
orders["week_start"] = (
    orders["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time.dt.strftime("%Y-%m-%d")
)
orders["is_night"] = orders["hour_ist"].between(0, 3)
orders["parent_order_id"] = orders["order_id"].str.replace(
    r"-R$", "", regex=True
)

orders = orders.sort_values("created_at_ist").reset_index(drop=True)

print("\n6. SAVING CLEANED DATASETS")

orders.to_csv(OUT / "orders_cleaned.csv", index=False)

delivered = orders.loc[orders["status"].eq("DELIVERED")].copy()
refunds = orders.loc[orders["status"].eq("REFUNDED")].copy()
cancelled = orders.loc[orders["status"].eq("CANCELLED")].copy()

delivered.to_csv(OUT / "delivered_orders.csv", index=False)
refunds.to_csv(OUT / "refunds.csv", index=False)
cancelled.to_csv(OUT / "cancelled_orders.csv", index=False)

customers.to_csv(OUT / "customers_cleaned.csv", index=False)
stores.to_csv(OUT / "stores_cleaned.csv", index=False)
riders.to_csv(OUT / "riders_cleaned.csv", index=False)

audit = {
    "raw_order_rows": raw_rows,
    "raw_exact_duplicate_rows": raw_exact_duplicates,
    "raw_repeated_order_id_extra_rows": raw_repeated_ids,
    "raw_duplicate_order_id_groups": raw_duplicate_groups,
    "raw_utc_timestamp_rows": raw_utc_rows,
    "raw_test_rows": raw_test_rows,
    "raw_refund_rows": raw_refund_rows,
    "rows_after_deduplication": after_dedup_rows,
    "rows_after_test_removal": after_test_rows,
    "duplicate_rows_removed": raw_rows - after_dedup_rows,
    "test_rows_removed_after_deduplication": after_dedup_rows - after_test_rows,
    "cleaned_rows_by_status": orders["status"].value_counts().to_dict(),
    "delivered_order_count": len(delivered),
    "refund_row_count": len(refunds),
    "cancelled_order_count": len(cancelled),
    "city_counts": orders["city"].value_counts().to_dict(),
    "night_order_count_in_all_periods": int(delivered["is_night"].sum()),
    "ist_start": str(orders["created_at_ist"].min()),
    "ist_end": str(orders["created_at_ist"].max())
}

with open(OUT / "cleaning_audit.json", "w", encoding="utf-8") as file:
    json.dump(audit, file, indent=4, default=str)

print("\n7. CLEANING SUMMARY")
print("Unique non-test transactions:", len(orders))
print("Delivered orders:", len(delivered))
print("Refund rows preserved:", len(refunds))
print("Cancelled orders:", len(cancelled))
print("Cities:", sorted(orders["city"].unique()))
print("\nFiles saved in:", OUT)
print("CLEANING COMPLETED SUCCESSFULLY")
