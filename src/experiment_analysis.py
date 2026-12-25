import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportions_ztest

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
DATA = BASE / "data" / "processed"
OUT = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28 00:00:00")
BOOTSTRAPS = 2000
SEED = 42

rng = np.random.default_rng(SEED)

print("Loading experiment data...")

orders = pd.read_csv(DATA / "orders_cleaned.csv")
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["is_night"] = orders["is_night"].astype(bool)

delivered = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at_ist"] >= LAUNCH)
].copy()

refunds = orders[orders["status"] == "REFUNDED"].copy()

parent_lookup = delivered[
    ["order_id", "created_at_ist"]
].rename(columns={"created_at_ist": "parent_created_at_ist"})

refunds = refunds.merge(
    parent_lookup,
    left_on="parent_order_id",
    right_on="order_id",
    how="inner",
    validate="many_to_one"
)

refund_by_order = (
    refunds.groupby("parent_order_id")["gmv"].sum()
)

delivered["refund_gmv"] = (
    delivered["order_id"].map(refund_by_order).fillna(0)
)

assignments = pd.read_csv(RAW / "experiment_assignment.csv")
customers = pd.read_csv(DATA / "customers_cleaned.csv")
stores = pd.read_csv(DATA / "stores_cleaned.csv")
stores["night_enabled"] = stores["night_enabled"].astype(bool)
rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    cost_sheet = json.load(f)

margin_rate = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]

rider_cost_map = rider_costs.set_index("hour")[
    "rider_cost_per_order"
].to_dict()

delivered["rider_cost"] = delivered["hour_ist"].map(rider_cost_map)

if delivered["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for one or more orders.")

delivered["variable_contribution"] = (
    margin_rate * (
        delivered["gmv"] +
        delivered["refund_gmv"] -
        delivered["discount"]
    )
    + delivered["delivery_fee"]
    - delivered["rider_cost"]
    - packaging_cost
)

enabled_stores = stores[stores["night_enabled"]]
last_date = delivered["created_at_ist"].max().normalize()
night_dates = pd.date_range(LAUNCH.normalize(), last_date, freq="D")

total_fixed_cost = (
    len(enabled_stores) *
    len(night_dates) *
    night_store_cost
)

night_order_count = int(delivered["is_night"].sum())

if night_order_count == 0:
    raise ValueError("No night orders found for fixed-cost allocation.")

fixed_cost_per_night_order = total_fixed_cost / night_order_count

delivered["allocated_night_fixed_cost"] = (
    delivered["is_night"].astype(int) *
    fixed_cost_per_night_order
)

delivered["contribution"] = (
    delivered["variable_contribution"] -
    delivered["allocated_night_fixed_cost"]
)

experiment = assignments.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

experiment_orders = delivered.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

user_metrics = experiment_orders.groupby("customer_id").agg(
    night_orders=("is_night", "sum"),
    total_orders=("order_id", "count"),
    night_gmv=("gmv", lambda x: 0.0),
    contribution=("contribution", "sum")
)

night_aov = (
    experiment_orders[experiment_orders["is_night"]]
    .groupby("customer_id")["gmv"]
    .mean()
    .rename("user_night_aov")
)

user_metrics = user_metrics.drop(columns=["night_gmv"]).join(night_aov)

experiment = experiment.merge(
    user_metrics,
    left_on="customer_id",
    right_index=True,
    how="left"
)

experiment["night_orders"] = experiment["night_orders"].fillna(0)
experiment["total_orders"] = experiment["total_orders"].fillna(0)
experiment["contribution"] = experiment["contribution"].fillna(0)
experiment["night_converted"] = experiment["night_orders"] > 0
experiment["overall_converted"] = experiment["total_orders"] > 0

groups = ["control", "free_delivery"]

for group in groups:
    if group not in set(experiment["experiment_group"]):
        raise ValueError(f"Missing experiment group: {group}")

control = experiment[
    experiment["experiment_group"] == "control"
].copy()

treatment = experiment[
    experiment["experiment_group"] == "free_delivery"
].copy()

if len(control) == 0 or len(treatment) == 0:
    raise ValueError("One experiment group is empty.")

def bootstrap_difference(a, b, iterations=BOOTSTRAPS):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    differences = np.empty(iterations)

    for i in range(iterations):
        sample_a = rng.choice(a, size=len(a), replace=True)
        sample_b = rng.choice(b, size=len(b), replace=True)
        differences[i] = sample_b.mean() - sample_a.mean()

    return (
        float(b.mean() - a.mean()),
        float(np.percentile(differences, 2.5)),
        float(np.percentile(differences, 97.5))
    )

def report_metric(name, a, b, unit=""):
    difference, lower, upper = bootstrap_difference(a, b)

    print(f"\n{name}")
    print("Control mean:", round(float(np.mean(a)), 4))
    print("Free-delivery mean:", round(float(np.mean(b)), 4))
    print("Difference:", round(difference, 4), unit)
    print(
        "95% bootstrap CI:",
        round(lower, 4),
        "to",
        round(upper, 4),
        unit
    )

    return {
        "control_mean": float(np.mean(a)),
        "free_delivery_mean": float(np.mean(b)),
        "difference": difference,
        "ci_95_lower": lower,
        "ci_95_upper": upper
    }

print("\n1. RANDOMIZATION CHECK: CITY")

city_table = pd.crosstab(
    experiment["experiment_group"],
    experiment["city"]
)

chi2, city_p, dof, expected = chi2_contingency(city_table)

print(city_table.to_string())
print("Chi-square:", round(float(chi2), 4))
print("Degrees of freedom:", dof)
print("P-value:", f"{city_p:.8f}")

print("\n2. NIGHT CONVERSION")

conversion_counts = np.array([
    int(control["night_converted"].sum()),
    int(treatment["night_converted"].sum())
])

group_sizes = np.array([len(control), len(treatment)])

z_stat, conversion_p = proportions_ztest(
    conversion_counts,
    group_sizes
)

control_conversion = control["night_converted"].mean()
treatment_conversion = treatment["night_converted"].mean()

conversion_difference = (
    treatment_conversion - control_conversion
)

conversion_se = np.sqrt(
    control_conversion * (1 - control_conversion) / len(control)
    +
    treatment_conversion * (1 - treatment_conversion) / len(treatment)
)

conversion_ci = (
    conversion_difference - 1.96 * conversion_se,
    conversion_difference + 1.96 * conversion_se
)

print("Control conversion:", round(control_conversion * 100, 3), "%")
print("Free-delivery conversion:", round(treatment_conversion * 100, 3), "%")
print("Difference in percentage points:", round(conversion_difference * 100, 3))
print("95% CI:", tuple(round(x * 100, 3) for x in conversion_ci))
print("Z statistic:", round(float(z_stat), 4))
print("P-value:", f"{conversion_p:.8f}")

print("\n3. NIGHT ORDER FREQUENCY PER ASSIGNED USER")

frequency_result = report_metric(
    "Night orders per assigned user",
    control["night_orders"],
    treatment["night_orders"],
    "orders"
)

frequency_lift = (
    treatment["night_orders"].mean() /
    control["night_orders"].mean() - 1
) * 100

print("Relative lift:", round(float(frequency_lift), 2), "%")

print("\n4. NIGHT AOV AMONG NIGHT PURCHASERS")

control_aov = control["user_night_aov"].dropna()
treatment_aov = treatment["user_night_aov"].dropna()

aov_result = report_metric(
    "Customer-level night AOV",
    control_aov,
    treatment_aov,
    "INR"
)

print("\n5. CONTRIBUTION PER ASSIGNED USER")

contribution_result = report_metric(
    "Contribution per assigned user",
    control["contribution"],
    treatment["contribution"],
    "INR"
)

print("\n6. OVERALL CONVERSION")

overall_conversion_result = report_metric(
    "Overall conversion per assigned user",
    control["overall_converted"].astype(int),
    treatment["overall_converted"].astype(int),
    "proportion"
)

print("\n7. WEEKLY NOVELTY ANALYSIS")

experiment_orders["week_start"] = pd.to_datetime(
    experiment_orders["week_start"]
)

weekly = (
    experiment_orders[
        experiment_orders["is_night"]
    ]
    .groupby(["week_start", "experiment_group"])
    .size()
    .unstack(fill_value=0)
)

weekly_users = experiment.groupby("experiment_group")[
    "customer_id"
].nunique()

for group in groups:
    if group not in weekly.columns:
        weekly[group] = 0

weekly["control_per_user"] = weekly["control"] / weekly_users["control"]
weekly["free_delivery_per_user"] = (
    weekly["free_delivery"] / weekly_users["free_delivery"]
)

weekly["lift_pct"] = (
    weekly["free_delivery_per_user"] /
    weekly["control_per_user"].replace(0, np.nan) - 1
) * 100

print(weekly.round(4).to_string())
weekly.to_csv(OUT / "experiment_weekly_statistical.csv")

print("\n8. SAVING STATISTICAL RESULTS")

results = {
    "randomization_city": {
        "chi_square": float(chi2),
        "degrees_of_freedom": int(dof),
        "p_value": float(city_p)
    },
    "night_conversion": {
        "control_rate": float(control_conversion),
        "treatment_rate": float(treatment_conversion),
        "difference": float(conversion_difference),
        "ci_95": [float(x) for x in conversion_ci],
        "z_statistic": float(z_stat),
        "p_value": float(conversion_p)
    },
    "night_order_frequency": frequency_result,
    "night_order_frequency_lift_pct": float(frequency_lift),
    "night_aov_customer_level": aov_result,
    "contribution_per_assigned_user": contribution_result,
    "overall_conversion": overall_conversion_result,
    "fixed_cost_total": float(total_fixed_cost),
    "night_orders_for_fixed_cost_allocation": night_order_count,
    "fixed_cost_per_night_order": float(fixed_cost_per_night_order),
    "bootstrap_iterations": BOOTSTRAPS,
    "random_seed": SEED
}

with open(OUT / "experiment_statistical_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

print(json.dumps(results, indent=4))
print("\nSaved statistical results in:", OUT)
print("EXPERIMENT STATISTICAL ANALYSIS COMPLETED")
