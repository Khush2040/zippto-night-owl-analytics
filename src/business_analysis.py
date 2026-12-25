import pandas as pd
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
DATA = BASE / "data" / "processed"
OUT = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28 00:00:00")

print("Loading cleaned datasets...")

orders = pd.read_csv(DATA / "orders_cleaned.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["is_night"] = orders["is_night"].astype(bool)

delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[orders["status"] == "REFUNDED"].copy()

stores = pd.read_csv(DATA / "stores_cleaned.csv")
stores["night_enabled"] = stores["night_enabled"].astype(bool)

assignments = pd.read_csv(RAW / "experiment_assignment.csv")
customers = pd.read_csv(DATA / "customers_cleaned.csv")
rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    cost_sheet = json.load(f)

margin_rate = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]

since_launch = delivered[
    delivered["created_at_ist"] >= LAUNCH
].copy()

parent_lookup = delivered[
    ["order_id", "city", "created_at_ist", "is_night"]
].rename(columns={
    "city": "parent_city",
    "created_at_ist": "parent_created_at_ist",
    "is_night": "parent_is_night"
})

refund_parent = refunds.merge(
    parent_lookup,
    left_on="parent_order_id",
    right_on="order_id",
    how="left",
    validate="many_to_one"
)

if refund_parent["parent_created_at_ist"].isna().any():
    raise ValueError("Some refund rows have no matching delivered parent.")

refund_parent = refund_parent[
    refund_parent["parent_created_at_ist"] >= LAUNCH
].copy()

refund_by_order = (
    refund_parent.groupby("parent_order_id")["gmv"]
    .sum()
    .rename("refund_gmv")
)

since_launch = since_launch.merge(
    refund_by_order,
    left_on="order_id",
    right_index=True,
    how="left"
)

since_launch["refund_gmv"] = since_launch["refund_gmv"].fillna(0)

print("\n1. CLEANED DELIVERED ORDER COUNT")
print("All 16 weeks:", len(delivered))

print("\n2. NET GMV BY CITY SINCE LAUNCH")

gross_city = since_launch.groupby("city")["gmv"].sum()
refund_city = refund_parent.groupby("parent_city")["gmv"].sum()

city_gmv = pd.DataFrame({
    "gross_gmv": gross_city,
    "refund_gmv": refund_city
}).fillna(0)

city_gmv["net_gmv"] = city_gmv["gross_gmv"] + city_gmv["refund_gmv"]
city_gmv = city_gmv.sort_values("net_gmv", ascending=False)

print(city_gmv.round(2).to_string())
city_gmv.to_csv(OUT / "net_gmv_by_city.csv")

print("\n3. NIGHT ORDER SHARE SINCE LAUNCH")

night_orders = since_launch[since_launch["is_night"]]
day_orders = since_launch[~since_launch["is_night"]]

night_share = len(night_orders) / len(since_launch) * 100
print("Night orders:", len(night_orders))
print("Total delivered orders:", len(since_launch))
print("Night order share:", round(night_share, 2), "%")

print("\n4. AOV: NIGHT VS DAY")

aov = since_launch.groupby("is_night")["gmv"].agg(["sum", "count", "mean"])
aov.index = ["Day" if not x else "Night" for x in aov.index]
print(aov.round(2).to_string())

print("\n5. ON-TIME DELIVERY: NIGHT VS DAY")

since_launch["is_on_time"] = (
    since_launch["delivered_minutes"] <= since_launch["promised_minutes"]
)

on_time = since_launch.groupby("is_night")["is_on_time"].mean() * 100
on_time.index = ["Day" if not x else "Night" for x in on_time.index]
print(on_time.round(2).to_string())

print("\n6. CONTRIBUTION MARGIN: NIGHT VS DAY")

rider_cost_map = rider_costs.set_index("hour")["rider_cost_per_order"].to_dict()

since_launch["rider_cost"] = since_launch["hour_ist"].map(rider_cost_map)

if since_launch["rider_cost"].isna().any():
    raise ValueError("Rider cost missing for one or more order hours.")

since_launch["net_gmv_after_refunds"] = (
    since_launch["gmv"] + since_launch["refund_gmv"]
)

since_launch["net_revenue"] = (
    margin_rate * (
        since_launch["net_gmv_after_refunds"] - since_launch["discount"]
    ) + since_launch["delivery_fee"]
)

since_launch["variable_contribution"] = (
    since_launch["net_revenue"]
    - since_launch["rider_cost"]
    - packaging_cost
)

night_orders = since_launch[since_launch["is_night"]].copy()
day_orders = since_launch[~since_launch["is_night"]].copy()

last_date = since_launch["created_at_ist"].max().normalize()
night_dates = pd.date_range(LAUNCH.normalize(), last_date, freq="D")

enabled_stores = stores[stores["night_enabled"]].copy()

store_nights = pd.MultiIndex.from_product(
    [enabled_stores["store_id"], night_dates],
    names=["store_id", "night_date"]
).to_frame(index=False)

night_order_counts = (
    night_orders.groupby(["store_id", "order_date_ist"])
    .size()
    .rename("night_order_count")
    .reset_index()
    .rename(columns={"order_date_ist": "night_date"})
)

night_order_counts["night_date"] = pd.to_datetime(
    night_order_counts["night_date"]
)

store_nights = store_nights.merge(
    night_order_counts,
    on=["store_id", "night_date"],
    how="left"
)

store_nights["night_order_count"] = (
    store_nights["night_order_count"].fillna(0).astype(int)
)

store_nights = store_nights.merge(
    enabled_stores[["store_id", "city"]],
    on="store_id",
    how="left"
)

store_nights["fixed_cost"] = night_store_cost

total_fixed_cost = store_nights["fixed_cost"].sum()
zero_order_store_nights = int(
    (store_nights["night_order_count"] == 0).sum()
)

city_fixed_cost = store_nights.groupby("city")["fixed_cost"].sum()

night_variable = night_orders["variable_contribution"].sum()
day_variable = day_orders["variable_contribution"].sum()

night_margin = night_variable - total_fixed_cost
day_margin = day_variable

margin_summary = pd.DataFrame([
    {
        "period": "Night",
        "orders": len(night_orders),
        "variable_contribution": night_variable,
        "night_store_fixed_cost": total_fixed_cost,
        "total_contribution": night_margin,
        "contribution_per_order": night_margin / len(night_orders)
    },
    {
        "period": "Day",
        "orders": len(day_orders),
        "variable_contribution": day_variable,
        "night_store_fixed_cost": 0,
        "total_contribution": day_margin,
        "contribution_per_order": day_margin / len(day_orders)
    }
])

print("Night-enabled stores:", len(enabled_stores))
print("Night dates included:", len(night_dates))
print("Store-nights included:", len(store_nights))
print("Zero-order store-nights:", zero_order_store_nights)
print("Total night store fixed cost:", round(total_fixed_cost, 2))
print(margin_summary.round(2).to_string(index=False))

margin_summary.to_csv(OUT / "night_day_contribution_margin.csv", index=False)
store_nights.to_csv(OUT / "store_night_cost_allocation.csv", index=False)

print("\n7. CITY WITH LOWEST NIGHT CONTRIBUTION PER ORDER")

city_night_variable = (
    night_orders.groupby("city")["variable_contribution"].sum()
)

city_night_count = night_orders.groupby("city").size()

city_margin = pd.DataFrame({
    "night_orders": city_night_count,
    "variable_contribution": city_night_variable,
    "night_store_fixed_cost": city_fixed_cost
}).fillna(0)

city_margin["total_contribution"] = (
    city_margin["variable_contribution"]
    - city_margin["night_store_fixed_cost"]
)

city_margin["contribution_per_night_order"] = (
    city_margin["total_contribution"] / city_margin["night_orders"]
)

city_margin = city_margin.sort_values("contribution_per_night_order")
print(city_margin.round(2).to_string())

city_margin.to_csv(OUT / "night_contribution_by_city.csv")

print("\n8. NIGHT REPEAT RATE")

customer_night_counts = night_orders.groupby("customer_id").size()

repeat_customers = int((customer_night_counts >= 2).sum())
night_customers = int(customer_night_counts.size)

repeat_rate = repeat_customers / night_customers * 100

print("Customers with at least one night order:", night_customers)
print("Customers with two or more night orders:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")

print("\n9. REFUND RATE: NIGHT VS DAY")

refund_by_band = (
    refund_parent.groupby("parent_is_night")["gmv"].sum().abs()
)

gross_by_band = since_launch.groupby("is_night")["gmv"].sum()

refund_rates = pd.DataFrame({
    "gross_gmv": gross_by_band,
    "refunded_gmv": refund_by_band
}).fillna(0)

refund_rates["refund_rate_pct"] = (
    refund_rates["refunded_gmv"] / refund_rates["gross_gmv"] * 100
)

refund_rates.index = [
    "Night" if x else "Day" for x in refund_rates.index
]

print(refund_rates.round(2).to_string())
refund_rates.to_csv(OUT / "refund_rate_by_band.csv")

print("\n10. DUPLICATE ORDER ROWS REMOVED")

with open(DATA / "cleaning_audit.json", encoding="utf-8") as f:
    audit = json.load(f)

print("Duplicate order rows removed:", audit["duplicate_rows_removed"])
print("Exact duplicate rows (subset):", audit["raw_exact_duplicate_rows"])

print("\n11. RAW ROWS WITH UTC TIMESTAMPS")
print("UTC timestamp rows:", audit["raw_utc_timestamp_rows"])

print("\n12. EXPERIMENT: NIGHT ORDERS PER ASSIGNED USER")

experiment = assignments.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

experiment_orders = since_launch.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

night_experiment_orders = experiment_orders[
    experiment_orders["is_night"]
].copy()

night_user_counts = (
    night_experiment_orders.groupby("customer_id").size()
)

experiment["night_orders"] = (
    experiment["customer_id"].map(night_user_counts).fillna(0)
)

all_user_counts = experiment_orders.groupby("customer_id").size()
experiment["all_orders"] = (
    experiment["customer_id"].map(all_user_counts).fillna(0)
)

night_converted = set(night_experiment_orders["customer_id"])
all_converted = set(experiment_orders["customer_id"])

experiment["night_converted"] = experiment["customer_id"].isin(night_converted)
experiment["overall_converted"] = experiment["customer_id"].isin(all_converted)

group_summary = experiment.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean"),
    night_converted_users=("night_converted", "sum"),
    night_conversion_rate=("night_converted", "mean"),
    all_orders=("all_orders", "sum"),
    avg_all_orders_per_user=("all_orders", "mean"),
    overall_converted_users=("overall_converted", "sum"),
    overall_conversion_rate=("overall_converted", "mean")
)

group_aov = (
    night_experiment_orders.groupby("experiment_group")["gmv"].mean()
    .rename("night_aov")
)

group_summary = group_summary.join(group_aov)
group_summary["night_conversion_rate"] *= 100
group_summary["overall_conversion_rate"] *= 100

print("\nExperiment group sizes and results:")
print(group_summary.round(4).to_string())

group_summary.to_csv(OUT / "experiment_group_summary.csv")

free_group = group_summary.loc["free_delivery"]
control_group = group_summary.loc["control"]

night_order_lift = (
    free_group["avg_night_orders_per_user"]
    / control_group["avg_night_orders_per_user"] - 1
) * 100

print("\nNight orders per assigned user lift:", round(night_order_lift, 2), "%")

print("\nRANDOMIZATION CHECK: CITY DISTRIBUTION")
randomization = pd.crosstab(
    experiment["experiment_group"],
    experiment["city"],
    normalize="index"
) * 100

print(randomization.round(2).to_string())
randomization.to_csv(OUT / "experiment_randomization_city_check.csv")

print("\nEXPERIMENT WEEKLY NOVELTY ANALYSIS")

weekly = (
    night_experiment_orders.groupby(
        ["week_start", "experiment_group"]
    )
    .agg(night_orders=("order_id", "count"))
    .reset_index()
)

weekly_users = experiment.groupby("experiment_group")[
    "customer_id"
].nunique()

weekly["assigned_users"] = weekly["experiment_group"].map(weekly_users)
weekly["night_orders_per_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

weekly_pivot = weekly.pivot(
    index="week_start",
    columns="experiment_group",
    values="night_orders_per_user"
).fillna(0)

if {"free_delivery", "control"}.issubset(weekly_pivot.columns):
    weekly_pivot["lift_pct"] = (
        weekly_pivot["free_delivery"]
        / weekly_pivot["control"].replace(0, float("nan")) - 1
    ) * 100

print(weekly_pivot.round(4).to_string())
weekly_pivot.to_csv(OUT / "experiment_weekly_novelty.csv")

print("\nSAVING ANALYSIS ANSWERS")

answers = {
    "Q1_delivered_orders_all_periods": int(len(delivered)),
    "Q2_net_gmv_by_city_since_launch": city_gmv["net_gmv"].round(2).to_dict(),
    "Q3_night_order_share_pct": round(night_share, 2),
    "Q4_aov_night": round(float(night_orders["gmv"].mean()), 2),
    "Q4_aov_day": round(float(day_orders["gmv"].mean()), 2),
    "Q5_on_time_night_pct": round(float(on_time.get("Night", 0)), 2),
    "Q5_on_time_day_pct": round(float(on_time.get("Day", 0)), 2),
    "Q6_night_contribution_per_order": round(float(night_margin / len(night_orders)), 2),
    "Q6_day_contribution_per_order": round(float(day_margin / len(day_orders)), 2),
    "Q6_zero_order_store_nights": zero_order_store_nights,
    "Q6_total_night_store_fixed_cost": round(float(total_fixed_cost), 2),
    "Q7_lowest_city_night_contribution_per_order": str(city_margin.index[0]),
    "Q8_night_repeat_rate_pct": round(repeat_rate, 2),
    "Q9_refund_rate_by_band_pct": refund_rates["refund_rate_pct"].round(2).to_dict(),
    "Q10_duplicate_rows_removed": int(audit["duplicate_rows_removed"]),
    "Q11_raw_utc_timestamp_rows": int(audit["raw_utc_timestamp_rows"]),
    "Q12_night_orders_per_user": group_summary["avg_night_orders_per_user"].round(4).to_dict(),
    "Q12_night_order_lift_pct": round(float(night_order_lift), 2)
}

with open(OUT / "business_answers.json", "w", encoding="utf-8") as f:
    json.dump(answers, f, indent=4, default=str)

print("\nFINAL BUSINESS ANSWERS")
print(json.dumps(answers, indent=4, default=str))

print("\nAnalysis files saved in:", OUT)
print("BUSINESS ANALYSIS COMPLETED")
