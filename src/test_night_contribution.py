import numpy as np
import pandas as pd
from scipy.stats import ttest_ind

orders = pd.read_csv("data/processed/orders_cleaned.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["is_night"] = orders["is_night"].astype(bool)

night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= "2026-09-28") &
    orders["is_night"]
].copy()

refunds = orders[orders["status"] == "REFUNDED"]

refund_map = refunds.groupby("parent_order_id")["gmv"].sum()
night["refund_gmv"] = night["order_id"].map(refund_map).fillna(0)

import json

with open("data/raw/cost_sheet.json", encoding="utf-8") as f:
    costs = json.load(f)

riders = pd.read_csv("data/raw/cost_rider_by_hour.csv")
rider_map = riders.set_index("hour")["rider_cost_per_order"]

night["rider_cost"] = night["hour_ist"].map(rider_map)

night["variable_contribution"] = (
    costs["gross_margin_on_goods"] *
    (night["gmv"] + night["refund_gmv"] - night["discount"])
    + night["delivery_fee"]
    - night["rider_cost"]
    - costs["packaging_cost_per_order"]
)

night = night.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

user_metrics = night.groupby("customer_id").agg(
    contribution=("variable_contribution", "sum")
)

user_metrics = user_metrics.reindex(
    assignments["customer_id"]
).fillna(0)

user_metrics["experiment_group"] = (
    assignments.set_index("customer_id")
    .loc[user_metrics.index, "experiment_group"]
)

control = user_metrics.loc[
    user_metrics["experiment_group"] == "control",
    "contribution"
].to_numpy()

treatment = user_metrics.loc[
    user_metrics["experiment_group"] == "free_delivery",
    "contribution"
].to_numpy()

rng = np.random.default_rng(42)
iterations = 5000
differences = np.empty(iterations)

for i in range(iterations):
    a = rng.choice(control, len(control), replace=True)
    b = rng.choice(treatment, len(treatment), replace=True)
    differences[i] = b.mean() - a.mean()

difference = treatment.mean() - control.mean()
lower, upper = np.percentile(differences, [2.5, 97.5])
test = ttest_ind(treatment, control, equal_var=False)

print("NIGHT-ONLY VARIABLE CONTRIBUTION PER ASSIGNED USER")
print("Control:", round(control.mean(), 2))
print("Free delivery:", round(treatment.mean(), 2))
print("Difference:", round(difference, 2))
print("95% bootstrap CI:", round(lower, 2), "to", round(upper, 2))
print("Welch t-test p-value:", f"{test.pvalue:.8f}")
print("Bootstrap iterations:", iterations)
