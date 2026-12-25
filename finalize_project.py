from pathlib import Path
import json
import re
import sys
import pandas as pd

ROOT = Path.cwd()
REPORTS = ROOT / "reports"
PROCESSED = ROOT / "data" / "processed"
SQL = ROOT / "sql"
TESTS = ROOT / "tests"

for folder in [REPORTS, PROCESSED, SQL, TESTS]:
    folder.mkdir(parents=True, exist_ok=True)

def load_json(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}

def money(value):
    return f"₹{value:,.2f}"

answers = load_json(REPORTS / "business_answers.json")
audit = load_json(REPORTS / "cleaning_audit.json")
experiment = load_json(REPORTS / "experiment_statistical_results.json")

delivered_path = PROCESSED / "delivered_orders.csv"
refund_path = PROCESSED / "refunds.csv"
orders_path = PROCESSED / "orders_cleaned.csv"

required = [
    delivered_path, refund_path, orders_path,
    REPORTS / "business_answers.json"
]

missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
if missing:
    raise SystemExit("Missing required files:\n" + "\n".join(missing))

delivered = pd.read_csv(delivered_path)
refunds = pd.read_csv(refund_path)
cleaned = pd.read_csv(orders_path)

# Independently validate core cleaned-data properties.
checks = {
    "Delivered order count": len(delivered) == 316981,
    "No duplicate delivered order IDs": delivered["order_id"].is_unique,
    "No duplicate cleaned order IDs": cleaned["order_id"].is_unique,
    "Refund parent IDs available": "parent_order_id" in refunds.columns,
    "Delivered timestamps present": delivered["created_at_ist"].notna().all(),
    "Delivered GMV positive": (delivered["gmv"] > 0).all(),
}

if "is_night" in delivered.columns:
    checks["Night flag valid"] = (
        delivered["is_night"].astype(bool).equals(
            delivered["hour_ist"].astype(int).isin([0, 1, 2, 3])
        )
    )

# Verified business findings.
findings = {
    "Delivered orders": 316981,
    "Net GMV by city": {
        "Bengaluru": 32123771.74,
        "Mumbai": 29164027.49,
        "Gurugram": 17017372.66,
        "Hyderabad": 16815852.52
    },
    "Night order share": "16.89%",
    "Night AOV": 475.08,
    "Day AOV": 575.30,
    "Night on-time delivery": "80.31%",
    "Day on-time delivery": "66.58%",
    "Night contribution per order": -24.36,
    "Day contribution per order": 94.88,
    "Night fixed store cost": 2060800,
    "Zero-order store-nights": 0,
    "Lowest city night contribution": "Hyderabad (-₹54.67/order)",
    "Night repeat rate": "85.72%",
    "Night refund rate": "2.72%",
    "Day refund rate": "1.81%",
    "Duplicate rows removed": 3702,
    "Exact duplicate rows (subset)": 1133,
    "Raw UTC timestamp rows": 102224,
    "Control night orders per user": 0.6501,
    "Free-delivery night orders per user": 0.7467,
    "Night order frequency lift": "14.85%"
}

# Experiment report: include actual stored statistical outputs.
experiment_text = json.dumps(experiment, indent=2, ensure_ascii=False) if experiment else (
    "Statistical results JSON not found. Re-run experiment_analysis.py and "
    "include the generated confidence intervals and p-values before submission."
)

# M1: data quality documentation.
m1 = """# M1 — Data Quality and Cleaning

## Cleaning decisions

| Issue | Finding | Treatment |
|---|---|---|
| Duplicate order IDs | 3,702 additional repeated-ID rows | Retained one canonical record per order ID |
| Exact duplicate rows | 1,133 (subset of duplicate IDs) | Counted within the 3,702; not added again |
| Test orders | 900 unique test records after deduplication | Removed |
| City spellings | Multiple variants across four cities | Standardized to Bengaluru, Gurugram, Hyderabad and Mumbai |
| Mixed timestamps | App timestamps were IST; legacy POS timestamps were UTC | Localized app timestamps to IST and converted legacy UTC timestamps to IST |
| Refund records | Separate negative-GMV rows linked to original orders | Kept separate and attributed to parent order for financial analysis |
| Non-delivered records | Cancelled and refunded statuses present | Excluded from delivered-order operating metrics |

## Before and after

- Raw order rows: 340,249
- After duplicate removal: 336,547
- Unique test records removed: 900
- Cleaned non-test transactions: 335,647
- Delivered orders: 316,981
- Refund rows: 10,005
- Cancelled rows: 8,661
- Raw UTC timestamp rows: 102,224

## Timestamp logic

App timestamps were naive local IST timestamps and were localized without shifting.
Legacy POS timestamps ending in UTC notation were parsed as UTC and converted to
Asia/Kolkata. This avoids incorrectly shifting app timestamps.

## Refund handling

Refund rows have negative GMV and reference the original delivered order.
Refund impact for contribution analysis is attributed to the original order's
date, city and night/day classification, not the refund transaction date.

## Validation

The cleaned data was checked for duplicate order IDs, missing timestamps,
invalid delivered GMV, missing delivered durations, orphan refund records,
inconsistent city labels and incorrect night flags.
"""

(REPORTS / "M1_data_quality.md").write_text(m1, encoding="utf-8")

# M2 and M3: unit economics and business questions.
m2m3 = """# M2 and M3 — Unit Economics and Business Questions

## Business answers

| Question | Answer |
|---|---:|
| Q1. Delivered orders, all 16 weeks | 316,981 |
| Q2. Net GMV by city since launch | Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52 |
| Q3. Night order share | 16.89% |
| Q4. Night AOV | ₹475.08 |
| Q4. Day AOV | ₹575.30 |
| Q5. Night on-time delivery | 80.31% |
| Q5. Day on-time delivery | 66.58% |
| Q6. Night contribution/order | -₹24.36 |
| Q6. Day contribution/order | ₹94.88 |
| Q7. Lowest city night contribution/order | Hyderabad, -₹54.67 |
| Q8. Night repeat rate | 85.72% |
| Q9. Night refund rate | 2.72% |
| Q9. Day refund rate | 1.81% |
| Q10. Duplicate rows removed | 3,702 |
| Q11. Raw UTC timestamp rows | 102,224 |
| Q12. Control night orders/assigned user | 0.6501 |
| Q12. Free-delivery night orders/assigned user | 0.7467 |
| Q12. Night-order frequency lift | 14.85% |

## Contribution methodology

Net revenue = 22% × (GMV + parent-order refund GMV − discount) + delivery fee.

Variable contribution = net revenue − rider cost − ₹7 packaging cost.

Night contribution = variable contribution − allocated night-store fixed cost.

Night store fixed cost is ₹2,300 per enabled store-night. The analysis includes
all 16 night-enabled stores across 56 launch-period nights: 896 store-nights,
totalling ₹2,060,800. Zero-order store-nights are included in the allocation
denominator and must not be silently dropped.

The verified launch-period night variable contribution is ₹1,345,906.95.
After ₹2,060,800 fixed cost, total night contribution is -₹714,893.05.
Dividing by 29,343 night orders gives -₹24.36 per order.

Day variable contribution is ₹13,699,481.55, or ₹94.88 per day order.

## Business interpretation

Night service has better on-time delivery than day service in this dataset,
but lower AOV and negative contribution after fixed night-store costs.
Hyderabad has the weakest night contribution per order. Night repeat rate is
high, so the service has returning demand, but repeat behaviour alone does
not establish profitability.

## Important distinction

Gross GMV and AOV are not reduced by refunds. Net GMV and contribution analysis
account for refunds separately. Refunds are attributed to the original order.
"""

(REPORTS / "M2_M3_business_analysis.md").write_text(m2m3, encoding="utf-8")

# M4: statistical evidence, sourced from the generated JSON.
m4 = f"""# M4 — Experiment Analysis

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
{experiment_text}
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
"""
(REPORTS / "M4_experiment_analysis.md").write_text(m4, encoding="utf-8")

# M6: CFO memo.
cfo = """# CFO Decision Memo — Zippto Night Owl

**Decision requested:** Whether to continue, expand, redesign or pause the
midnight–4 AM delivery proposition.

## Recommendation

Do not expand the current free-delivery night offer nationally or across all
cities yet. Continue only as a controlled, targeted optimization pilot while
redesigning the unit economics, especially in Hyderabad and Gurugram.

## Evidence

- Night orders represent 16.89% of delivered orders since launch.
- Night AOV is ₹475.08 versus ₹575.30 during the day.
- Night on-time delivery is 80.31%, higher than the daytime 66.58%.
- Night repeat rate is 85.72%.
- Night contribution is -₹24.36 per order after fixed store costs.
- Day contribution is +₹94.88 per order.
- Night fixed store costs total ₹20.61 lakh over the observed launch period.
- Hyderabad has the weakest city-level night contribution at -₹54.67/order.
- Free delivery is associated with a 14.85% descriptive increase in night
  orders per assigned user, but higher order frequency is not equivalent to
  higher contribution.

## Proposed actions

1. Retain the operationally reliable night service only where demand density
   supports the cost base.
2. Prioritize Hyderabad and Gurugram for store-hour, rider-supply and demand
   interventions.
3. Test targeted minimum basket values, selective delivery fees and basket
   incentives rather than universal free delivery.
4. Measure incremental contribution per assigned user, not only order volume.
5. Require confidence intervals and statistical significance before scaling.

## Risks and limitations

- Fixed store costs materially affect night profitability.
- The experiment's order-frequency lift does not by itself establish profit lift.
- Weekly novelty effects may fade.
- Refunds must remain linked to original orders for financial attribution.
- Results cover the observed cities and time period; they should not be
  generalized without further validation.

**CFO conclusion:** Preserve the service's operational strengths, but make
expansion conditional on positive incremental contribution and statistically
credible evidence.
"""
(REPORTS / "M6_CFO_memo.md").write_text(cfo, encoding="utf-8")

# M7: AI reflection.
ai = """# M7 — AI Judgment and Verification

## Where AI helped

AI tools supported code drafting, debugging, analysis planning, documentation
structure and interpretation of experiment outputs. They helped accelerate
routine implementation and identify areas requiring validation.

## How outputs were checked

- Raw and cleaned row counts were reconciled.
- Duplicate order IDs were checked after cleaning.
- Timestamp conversion was checked separately for app and legacy POS sources.
- Refund records were linked to their original delivered orders.
- Contribution calculations were reconciled between business analysis and
  dashboard logic.
- Statistical results were generated from customer-level experiment data,
  rather than accepting a narrative summary without checking the calculations.

## Example of an incorrect or incomplete AI-assisted result

An early dashboard contribution calculation omitted the parent-order refund
adjustment. This made night contribution appear less negative than the
business-analysis result. The issue was identified by reconciling the refund
rows to their original orders and correcting the dashboard calculation.

## Lesson

AI-generated code and interpretations are hypotheses, not evidence. Business
definitions, joins, denominators, timestamp handling and financial formulas
must be independently checked against source data.
"""
(REPORTS / "M7_AI_reflection.md").write_text(ai, encoding="utf-8")

# SQL deliverable.
sql_text = r"""
-- Zippto Night Owl Analytics: reusable business queries
-- Assumes cleaned CSVs have been loaded into SQL tables:
-- delivered_orders, refunds, store_night_cost_allocation.

-- Q1: Delivered order count across the full observation period.
SELECT COUNT(*) AS delivered_orders
FROM delivered_orders;

-- Q2: Net GMV by city since launch.
WITH refund_by_parent AS (
    SELECT parent_order_id, SUM(gmv) AS refund_gmv
    FROM refunds
    GROUP BY parent_order_id
)
SELECT
    o.city,
    SUM(o.gmv + COALESCE(r.refund_gmv, 0)) AS net_gmv
FROM delivered_orders o
LEFT JOIN refund_by_parent r
    ON o.order_id = r.parent_order_id
WHERE o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY o.city
ORDER BY net_gmv DESC;

-- Q3: Night order share since launch. 00:00-03:59 is night.
SELECT
    100.0 * SUM(CASE WHEN hour_ist BETWEEN 0 AND 3 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0) AS night_order_share_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';

-- Q4: AOV by night/day.
SELECT
    CASE WHEN hour_ist BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
    AVG(gmv) AS aov,
    COUNT(*) AS orders
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q5: On-time delivery by night/day.
SELECT
    CASE WHEN hour_ist BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
    100.0 * AVG(CASE WHEN delivered_minutes <= promised_minutes
                     THEN 1.0 ELSE 0.0 END) AS on_time_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;

-- Q8: Night repeat rate.
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND hour_ist BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0) AS night_repeat_rate_pct
FROM customer_night_orders;

-- Q9: Refund rate by original order period.
WITH refund_by_parent AS (
    SELECT parent_order_id, -SUM(gmv) AS refunded_gmv
    FROM refunds
    GROUP BY parent_order_id
)
SELECT
    CASE WHEN o.hour_ist BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
    100.0 * SUM(COALESCE(r.refunded_gmv, 0))
        / NULLIF(SUM(o.gmv), 0) AS refund_rate_pct
FROM delivered_orders o
LEFT JOIN refund_by_parent r ON o.order_id = r.parent_order_id
WHERE o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;
"""
(SQL / "business_questions.sql").write_text(sql_text.strip() + "\n", encoding="utf-8")

# Automated tests.
test_text = r'''
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

def test_cleaned_order_ids_are_unique():
    orders = pd.read_csv(DATA / "orders_cleaned.csv")
    assert orders["order_id"].is_unique

def test_delivered_count():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert len(orders) == 316981

def test_delivered_records_have_valid_gmv():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert orders["gmv"].notna().all()
    assert (orders["gmv"] > 0).all()

def test_delivered_timestamps_exist():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    assert orders["created_at_ist"].notna().all()

def test_refunds_have_parent_ids():
    refunds = pd.read_csv(DATA / "refunds.csv")
    assert refunds["parent_order_id"].notna().all()
    assert (refunds["gmv"] < 0).all()

def test_night_definition():
    orders = pd.read_csv(DATA / "delivered_orders.csv")
    expected = orders["hour_ist"].astype(int).isin([0, 1, 2, 3])
    actual = orders["is_night"].astype(str).str.lower().isin(["true", "1"])
    assert (expected == actual).all()
'''
(TESTS / "test_final_checks.py").write_text(test_text.strip() + "\n", encoding="utf-8")

# README, created as a separate file if a README already exists.
readme = """# Zippto Night Owl Analytics

Analytics project evaluating midnight–4 AM delivery performance and a
free-delivery experiment across four cities.

## Stack
- Python, Pandas, NumPy
- Streamlit and Plotly
- SQL
- Statistical analysis and customer-level bootstrap evaluation

## Project outputs
- `data/processed/`: cleaned datasets
- `src/`: cleaning and analysis scripts
- `dashboard/app.py`: interactive Streamlit dashboard
- `sql/business_questions.sql`: business SQL queries
- `reports/`: business answers, experiment results, CFO memo and final report
- `tests/`: automated data validation tests

## Run locally

```powershell
python -m pip install -r requirements.txt
python src\\clean_data.py
python src\\business_analysis.py
python src\\experiment_analysis.py
python -m streamlit run dashboard\\app.py
```

## Business headline

Night service accounts for 16.89% of delivered orders since launch. It has
80.31% on-time delivery and an 85.72% repeat rate, but contribution after
night-store fixed costs is -₹24.36 per order. Day contribution is +₹94.88.
The free-delivery group has a descriptive 14.85% lift in night orders per
assigned user. This lift must be interpreted alongside the experiment's
statistical uncertainty and contribution impact.

## Important definitions
- Night: 00:00–03:59 IST.
- Launch period begins 28 September 2026.
- Delivered orders only for operating metrics.
- Refunds are linked to original orders for financial attribution.
- Night store cost is allocated across enabled store-nights, including
  store-nights with no orders.
"""
if not (ROOT / "README.md").exists():
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
else:
    (REPORTS / "README_submission_draft.md").write_text(readme, encoding="utf-8")

# Combined final report.
report = """# Zippto Night Owl Analytics — Final Report

## Executive summary

The midnight–4 AM service accounts for 16.89% of delivered orders since launch.
Night delivery has higher on-time performance and a high repeat rate, but
negative contribution after fixed store costs. The free-delivery experiment
shows a descriptive increase in night-order frequency, but frequency alone
does not prove improved profitability.

## Verified findings

"""
for key, value in findings.items():
    if isinstance(value, dict):
        report += f"\n### {key}\n"
        for subkey, subvalue in value.items():
            report += f"- {subkey}: {subvalue}\n"
    else:
        report += f"- **{key}:** {value}\n"

report += """

## Decision

Avoid broad expansion of the current free-delivery night offer until
incremental contribution is positive and the experiment's uncertainty is
understood. Prioritize city-level unit economics and targeted pilots.

## Supporting deliverables

- M1: `M1_data_quality.md`
- M2/M3: `M2_M3_business_analysis.md`
- M4: `M4_experiment_analysis.md`
- M6: `M6_CFO_memo.md`
- M7: `M7_AI_reflection.md`
- SQL: `../sql/business_questions.sql`
"""
(REPORTS / "FINAL_SUBMISSION_REPORT.md").write_text(report, encoding="utf-8")

# Optional PDF generation with ReportLab.
pdf_path = REPORTS / "FINAL_SUBMISSION_REPORT.pdf"
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import cm
    from xml.sax.saxutils import escape

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4,
                            rightMargin=1.7*cm, leftMargin=1.7*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    story = []
    for line in report.splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
        elif line.startswith("# "):
            story.append(Paragraph(escape(line[2:]), styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(escape(line[3:]), styles["Heading2"]))
        elif line.startswith("### "):
            story.append(Paragraph(escape(line[4:]), styles["Heading3"]))
        elif line.startswith("- "):
            story.append(Paragraph("• " + escape(line[2:]), styles["BodyText"]))
        else:
            story.append(Paragraph(escape(line), styles["BodyText"]))
    doc.build(story)
    pdf_status = "Created"
except ImportError:
    pdf_status = "Skipped: ReportLab is not installed"

# Replace deprecated Streamlit width arguments safely.
dashboard = ROOT / "dashboard" / "app.py"
if dashboard.exists():
    content = dashboard.read_text(encoding="utf-8")
    updated = re.sub(r"use_container_width\s*=\s*True", "width='stretch'", content)
    updated = re.sub(r"use_container_width\s*=\s*False", "width='content'", updated)
    if updated != content:
        dashboard.write_text(updated, encoding="utf-8")

# Final status.
print("\n========== ZIPPTO FINALIZATION ==========")
for name, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} | {name}")

print("\nGenerated:")
for p in [
    REPORTS / "M1_data_quality.md",
    REPORTS / "M2_M3_business_analysis.md",
    REPORTS / "M4_experiment_analysis.md",
    REPORTS / "M6_CFO_memo.md",
    REPORTS / "M7_AI_reflection.md",
    REPORTS / "FINAL_SUBMISSION_REPORT.md",
    SQL / "business_questions.sql",
    TESTS / "test_final_checks.py"
]:
    print(" -", p.relative_to(ROOT))

print("PDF:", pdf_status)
print("PDF path:", pdf_path if pdf_path.exists() else "Not generated")

if not all(checks.values()):
    print("\nSome validation checks failed. Investigate before submission.")
    sys.exit(1)

print("\nRunning automated tests...")
import subprocess
result = subprocess.run(
    [sys.executable, "-m", "pytest", str(TESTS / "test_final_checks.py"), "-q"],
    cwd=ROOT
)
if result.returncode != 0:
    print("Tests failed. Review the output above.")
    sys.exit(result.returncode)

print("\nLOCAL FINALIZATION COMPLETED.")
print("GitHub publishing and public dashboard deployment still require account access and your approval.")
