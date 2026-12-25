import pandas as pd

orders = pd.read_csv("data/processed/delivered_orders.csv")
costs = pd.read_csv("reports/store_night_cost_allocation.csv")

orders["order_date_ist"] = pd.to_datetime(orders["order_date_ist"])
costs["night_date"] = pd.to_datetime(costs["night_date"])

orders = orders[
    (orders["order_date_ist"] >= "2026-09-28")
    & (orders["is_night"] == True)
].copy()

orders = orders.merge(
    costs[["store_id", "night_date", "night_order_count", "fixed_cost"]],
    left_on=["store_id", "order_date_ist"],
    right_on=["store_id", "night_date"],
    how="left"
)

orders["fixed_cost_per_order"] = (
    orders["fixed_cost"] / orders["night_order_count"]
)

orders["rider_cost"] = orders["hour_ist"].map({
    0:58, 1:58, 2:58, 3:58,
    4:42, 5:42,
    **{h:34 for h in range(6,22)},
    22:42, 23:42
})

orders["variable_contribution"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
    - orders["rider_cost"]
    - 7
)

orders["full_contribution"] = (
    orders["variable_contribution"]
    - orders["fixed_cost_per_order"]
)

print("Night orders:", len(orders))
print("Unmatched cost rows:", orders["fixed_cost"].isna().sum())
print("Variable contribution:", round(orders["variable_contribution"].sum(), 2))
print("Allocated fixed cost:", round(orders["fixed_cost_per_order"].sum(), 2))
print("Total contribution:", round(orders["full_contribution"].sum(), 2))
print("Contribution per order:", round(orders["full_contribution"].mean(), 2))
print("Expected fixed cost:", round(costs["fixed_cost"].sum(), 2))
print("Expected night orders in report:", int(costs["night_order_count"].sum()))
