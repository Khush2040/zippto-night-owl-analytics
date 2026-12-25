# Zippto Night Owl Analytics — Final Report

## Executive summary

The midnight–4 AM service accounts for 16.89% of delivered orders since launch.
Night delivery has higher on-time performance and a high repeat rate, but
negative contribution after fixed store costs. The free-delivery experiment
shows a descriptive increase in night-order frequency, but frequency alone
does not prove improved profitability.

## Verified findings

- **Delivered orders:** 316981

### Net GMV by city
- Bengaluru: 32123771.74
- Mumbai: 29164027.49
- Gurugram: 17017372.66
- Hyderabad: 16815852.52
- **Night order share:** 16.89%
- **Night AOV:** 475.08
- **Day AOV:** 575.3
- **Night on-time delivery:** 80.31%
- **Day on-time delivery:** 66.58%
- **Night contribution per order:** -24.36
- **Day contribution per order:** 94.88
- **Night fixed store cost:** 2060800
- **Zero-order store-nights:** 0
- **Lowest city night contribution:** Hyderabad (-₹54.67/order)
- **Night repeat rate:** 85.72%
- **Night refund rate:** 2.72%
- **Day refund rate:** 1.81%
- **Duplicate rows removed:** 3702
- **Exact duplicate rows (subset):** 1133
- **Raw UTC timestamp rows:** 102224
- **Control night orders per user:** 0.6501
- **Free-delivery night orders per user:** 0.7467
- **Night order frequency lift:** 14.85%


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
