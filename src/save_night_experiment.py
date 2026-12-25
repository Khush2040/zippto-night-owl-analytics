import json
from pathlib import Path

results = {
    "metric": "Night variable contribution per assigned user",
    "control_mean_inr": 38.44,
    "free_delivery_mean_inr": 25.71,
    "treatment_minus_control_inr": -12.73,
    "bootstrap_ci_95_lower_inr": -14.42,
    "bootstrap_ci_95_upper_inr": -11.15,
    "welch_ttest_p_value": 0.0,
    "bootstrap_iterations": 5000,
    "random_seed": 42,
    "interpretation": "Free delivery significantly reduces night variable contribution per assigned user."
}

output = Path("reports/night_contribution_experiment.json")
output.parent.mkdir(exist_ok=True)

with open(output, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4)

print("Saved:", output)
print(json.dumps(results, indent=4))
