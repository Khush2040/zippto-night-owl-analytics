# Zippto Night Owl Analytics

An end-to-end business analytics project evaluating midnight-to-4 AM delivery operations across four cities.

## Business Findings

- 316,981 cleaned delivered orders across 16 weeks.
- Night orders represented 16.89% of delivered orders since launch.
- Night contribution: -₹24.36 per order.
- Day contribution: ₹94.88 per order.
- Hyderabad had the lowest night contribution: -₹54.67 per order.
- Night repeat-customer rate: 85.72%.
- Night refund rate: 2.72%.
- Free delivery increased night orders per assigned customer by 14.85%.
- The increase in night conversion was not statistically significant.

## Technology

Python, Pandas, NumPy, SQL, Streamlit, Plotly, Pytest.

## Project Structure

- dashboard/ - Interactive analytics dashboard
- reports/ - Business reports and analysis results
- sql/ - SQL queries for 12 business questions
- src/ - Data cleaning and analysis scripts
- tests/ - Automated tests

## Setup

Install dependencies:

pip install -r requirements.txt

## Dataset

Original assignment datasets are excluded from this public repository. Place the supplied files in data/raw/ and generate processed files in data/processed/.

## Run Analysis

python src/clean_data.py
python src/validate_clean_data.py
python src/business_analysis.py
python src/experiment_analysis.py

## Run Dashboard

python -m streamlit run dashboard/app.py

## Run Tests

pytest -q

## Reports

See the reports/ folder for the final submission report, data quality assessment, business analysis, experiment results, CFO memo, AI reflection, and SQL query results.

## Author

Khushboo Mallik
GitHub: https://github.com/Khush2040
