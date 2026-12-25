# Zippto Night Owl Analytics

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
python src\clean_data.py
python src\business_analysis.py
python src\experiment_analysis.py
python -m streamlit run dashboard\app.py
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
