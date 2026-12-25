import json
import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(".")
RAW = BASE / "data" / "raw"
DATA = BASE / "data" / "processed"

orders = pd.read_csv(DATA / "orders_cleaned.csv")
assignments = pd.read_csv(RAW / "experiment_assignment.csv")
stores = pd.read_csv(DATA / "stores_cleaned.csv")
riders = pd.read_csv(RAW / "cost_rider_by_hour.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["is_night"] = orders["is_night"].astype(bool)
stores["night_enabled"] = stores["night_enabled"].astype(bool)

delivered = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= "2026-09-28")
].copy()

refunds = orders[orders["status"] == "REFUNDED"].copy()

refund_lookup = delivered[["order_id"]].merge(
    refunds.groupby("parent_order_id")["gmv"].sum().rename("refund_gmv"),
    left_on="order_id",
    right_index=True,
    how="left"
)

delivered["refund_gmv"] = refund_lookup["refund_gmv"].fillna(0).values

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    costs = json.load(f)

delivered["rider_cost"] = delivered["hour_ist"].map(
    riders.set_index("hour")["rider_cost_per_order"]
)

delivered["variable_contribution"] = (
    costs["gross_margin_on_goods"] *
    (delivered["gmv"] + delivered["refund_gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
    - delivered["rider_cost"]
    - costs["packaging_cost_per_order"]
)

night = delivered[delivered["is_night"]].copy()

night_dates = pd.date_range(
    "2026-09-28",
    delivered["created_at_ist"].max().normalize(),
    freq="D"
)

fixed_cost = (
    stores["night_enabled"].sum()
    * len(night_dates)
    * costs["night_store_cost_per_store_per_night_inr"]
)

fixed_cost_per_order = fixed_cost / len(night)

night["contribution"] = (
    night["variable_contribution"] - fixed_cost_per_order
)

night_user = night.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    night_contribution=("contribution", "sum")
)

experiment = assignments.merge(
    night_user,
    on="customer_id",
    how="left"
)

experiment[["night_orders", "night_contribution"]] = (
    experiment[["night_orders", "night_contribution"]].fillna(0)
)

print("\nNIGHT CONTRIBUTION PER ASSIGNED USER")

print(
    experiment.groupby("experiment_group").agg(
        assigned_users=("customer_id", "nunique"),
        night_orders=("night_orders", "sum"),
        avg_night_orders=("night_orders", "mean"),
        total_night_contribution=("night_contribution", "sum"),
        avg_night_contribution=("night_contribution", "mean")
    ).round(3).to_string()
)

print("\nNIGHT CONTRIBUTION PER ORDER")

print(
    night.groupby(
        night["customer_id"].map(
            assignments.set_index("customer_id")["experiment_group"]
        )
    )["contribution"].agg(["count", "mean", "sum"]).round(2)
)
