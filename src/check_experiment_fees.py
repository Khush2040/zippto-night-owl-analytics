import pandas as pd

orders = pd.read_csv("data/processed/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

orders = orders[
    orders["created_at_ist"] >= "2026-09-28"
].copy()

orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

orders["is_night"] = orders["hour_ist"].between(0, 3)

print("\nDELIVERY FEE BY EXPERIMENT GROUP")
print(
    orders.groupby("experiment_group")["delivery_fee"]
    .agg(["count", "mean", "sum", "min", "max"])
    .round(2)
)

print("\nNIGHT DELIVERY FEE BY GROUP")
print(
    orders[orders["is_night"]]
    .groupby("experiment_group")["delivery_fee"]
    .agg(["count", "mean", "sum"])
    .round(2)
)

print("\nZERO DELIVERY FEE SHARE")
print(
    orders.assign(zero_fee=orders["delivery_fee"].eq(0))
    .groupby("experiment_group")["zero_fee"]
    .mean()
    .mul(100)
    .round(2)
)
