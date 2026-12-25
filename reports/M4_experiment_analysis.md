# M4 — Experiment Analysis

## Experiment design

Users were assigned to control or free_delivery groups. The analysis uses
assigned users as the denominator for per-user outcomes.

Verified descriptive results:

- Control assigned users: 20,902
- Free-delivery assigned users: 21,098
- Control night orders: 13,589
- Free-delivery night orders: 15,754
- Control night orders per assigned user: 0.6501
- Free-delivery night orders per assigned user: 0.7467
- Descriptive night-order frequency lift: 14.85%

## Randomization check

City distribution was similar across groups. The previously computed
city-distribution chi-square statistic was 2.4062 with p = 0.49248948.

## Statistical results file

The complete stored experiment output is included below. Verify that confidence
intervals and p-values are present and retain full precision before submission.

```json
{
  "randomization_city": {
    "chi_square": 2.4061572696258606,
    "degrees_of_freedom": 3,
    "p_value": 0.4924894781041237
  },
  "night_conversion": {
    "control_rate": 0.2117500717634676,
    "treatment_rate": 0.21528106929566784,
    "difference": 0.0035309975322002363,
    "ci_95": [
      -0.004307193715275033,
      0.011369188779675505
    ],
    "z_statistic": -0.8829200723548178,
    "p_value": 0.3772794577213896
  },
  "night_order_frequency": {
    "control_mean": 0.6501291742416994,
    "free_delivery_mean": 0.74670584889563,
    "difference": 0.0965766746539306,
    "ci_95_lower": 0.0667427884302497,
    "ci_95_upper": 0.12433655380558443
  },
  "night_order_frequency_lift_pct": 14.854997818945147,
  "night_aov_customer_level": {
    "control_mean": 474.33802610329616,
    "free_delivery_mean": 473.89300512317925,
    "difference": -0.44502098011690805,
    "ci_95_lower": -6.327816479501953,
    "ci_95_upper": 5.489040389899619
  },
  "contribution_per_assigned_user": {
    "control_mean": 316.4584988517539,
    "free_delivery_mean": 301.92307138120395,
    "difference": -14.535427470549962,
    "ci_95_lower": -20.346266415602855,
    "ci_95_upper": -8.358250811707746
  },
  "overall_conversion": {
    "control_mean": 0.8945555449239307,
    "free_delivery_mean": 0.894966347521092,
    "difference": 0.0004108025971613083,
    "ci_95_lower": -0.005481520962647013,
    "ci_95_upper": 0.006338130887548803
  },
  "fixed_cost_total": 2060800.0,
  "night_orders_for_fixed_cost_allocation": 29343,
  "fixed_cost_per_night_order": 70.23140101557442,
  "bootstrap_iterations": 2000,
  "random_seed": 42
}
```

## Weekly pattern

The descriptive weekly frequency lift started at 36.57% and generally declined,
reaching approximately zero in the final observed week (-0.03%). This is
consistent with a novelty effect, although weekly variation should not be
treated as proof of a causal decay mechanism.

## Interpretation

The 14.85% frequency lift is descriptive. It must be considered alongside
conversion, AOV, contribution, confidence intervals and statistical tests.
A higher order frequency does not automatically mean higher profit.
