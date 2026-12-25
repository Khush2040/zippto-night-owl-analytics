# Zippto Night Owl Analytics
## Final Business Analytics Report

**Project:** Midnight–4 AM Delivery Performance and Profitability Analysis  
**Business:** Zippto  
**Analysis period:** 16 weeks, beginning 3 August 2026  
**Night service launch:** 28 September 2026  
**Night definition:** 00:00–03:59 IST  
**Prepared for:** Business Leadership and Finance Team

---

# 1. Executive Summary

Zippto introduced midnight–4 AM delivery across four cities to evaluate customer demand, delivery performance and the commercial potential of late-night operations.

This project evaluates the performance of the service using delivered orders, refunds, store-level night costs, customer activity and experiment assignment data.

The analysis covers 16 weeks of operational data, with particular attention to the period following the night-service launch on 28 September 2026.

The findings reveal a mixed business outcome.

Night delivery accounts for **16.89% of delivered orders since launch**. Operational performance is relatively strong, with an on-time delivery rate of **80.31%**, compared with **66.58% during the day**. Night customers also demonstrate a high repeat rate of **85.72%**.

However, the financial performance raises concerns. Average night order value is ₹475.08, below the daytime average of ₹575.30. More importantly, night contribution after fixed store costs is **negative ₹24.36 per order**, compared with positive ₹94.88 per daytime order.

The free-delivery experiment shows a descriptive increase of **14.85% in night orders per assigned user**. However, increased order frequency does not automatically establish improved profitability. The available results do not justify broad expansion of the offer.

The analysis therefore recommends retaining the operational strengths of the night service while redesigning its economics through targeted city-level interventions, more selective incentives and stronger measurement of incremental contribution.

## Key Findings at a Glance

| Metric | Result |
|---|---:|
| Total delivered orders | 316,981 |
| Night order share since launch | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -₹24.36 |
| Day contribution per order | ₹94.88 |
| Night fixed store costs | ₹20,60,800 |
| Night repeat customer rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Lowest city night contribution | Hyderabad: -₹54.67/order |
| Free-delivery frequency lift | 14.85% |

**Overall conclusion:** Night delivery demonstrates meaningful customer demand and operational potential, but its current unit economics do not support unrestricted expansion.

---

# 2. Project Overview and Business Objectives

## 2.1 Business Context

Zippto launched its midnight–4 AM delivery service across Bengaluru, Mumbai, Gurugram and Hyderabad.

The business objective was to understand whether late-night delivery could become a sustainable additional revenue stream.

While order volume is an important indicator of demand, a successful delivery proposition must also generate sufficient contribution to cover the costs of operating during low-demand hours.

The analysis therefore considers customer demand, operational reliability, order economics, refunds, fixed store costs and experiment outcomes together.

## 2.2 Business Questions

The project addresses the following questions:

1. How many delivered orders were recorded during the observation period?
2. Which cities generated the highest net GMV since launch?
3. What proportion of delivered orders occurred during night hours?
4. How does average order value compare between night and day?
5. How does on-time delivery performance compare between night and day?
6. How does contribution per order compare between night and day after relevant costs?
7. Which city has the weakest night contribution per order?
8. What proportion of night customers placed repeat orders?
9. How do refund rates compare between night and day?
10. How many duplicate order records were removed during cleaning?
11. How many raw records originated from the UTC-timestamp source?
12. Did the free-delivery experiment increase night orders per assigned customer?

These questions connect operational performance with financial sustainability and customer behaviour.

## 2.3 Scope

The analysis includes:

- Four operating cities: Bengaluru, Mumbai, Gurugram and Hyderabad.
- Sixteen weeks of source data.
- Delivered orders and associated refunds.
- Night store-cost allocations.
- Customer experiment assignments.
- Customer ordering behaviour.
- Night versus daytime comparisons.

Night hours are defined consistently as 00:00 through 03:59 IST. The 04:00 hour is classified as daytime.

The night-service launch date is 28 September 2026. Post-launch comparisons use this date as the starting point.

---

# 3. Dataset Overview and Data Preparation

## 3.1 Data Overview

The project uses operational datasets covering orders, refunds, customer experiment assignments and store-level night costs.

The major datasets support different parts of the analysis:

| Dataset | Analytical purpose |
|---|---|
| Raw orders | Original transaction records and source-system information |
| Cleaned delivered orders | Order-level performance and financial analysis |
| Refund records | Refund attribution to original orders |
| Experiment assignments | Treatment and control group comparison |
| Night cost allocation | Fixed store-cost analysis |

The delivered-order dataset contains the cleaned order-level information used for the main operational and financial analysis.

## 3.2 Data Cleaning

Data preparation was an important part of the project because inaccurate records could materially affect order counts, profitability calculations and customer-level metrics.

The cleaning process addressed duplicate records, test data, missing values, timestamp handling and inconsistent fields.

### Cleaning Summary

| Data preparation item | Result |
|---|---:|
| Raw source records | 340,249 |
| Cleaned delivered orders | 316,981 |
| Refund records | 10,005 |
| Cancelled orders | 8,661 |
| Duplicate order IDs removed | 3,702 |
| Exact duplicate rows within the duplicate subset | 1,133 |
| Unique test records removed | 900 |
| Raw UTC timestamp records | 102,224 |

Exact duplicate rows are a subset of the duplicate records removed. These figures should not be added together.

## 3.3 Duplicate Handling

Duplicate order identifiers were checked to prevent repeated transactions from inflating the delivered-order count and associated financial metrics.

A total of 3,702 duplicate order records were removed.

Within this group, 1,133 were identified as exact duplicate rows.

The distinction matters because duplicate identifiers and completely identical records are not necessarily the same data-quality issue.

## 3.4 Test Record Handling

Test records were excluded from the analytical dataset to avoid including non-business activity in operational performance and financial calculations.

A total of 900 unique test records were removed.

## 3.5 Timestamp Standardization

The source data included records from a legacy system that supplied timestamps in UTC.

A total of 102,224 raw records were identified as originating from this UTC-based source.

These timestamps were converted to Indian Standard Time before assigning the night or daytime classification.

This step was essential because a UTC timestamp cannot be directly interpreted as an Indian local delivery hour without conversion.

The project uses IST consistently for:

- Night versus day classification.
- Hourly analysis.
- Order-date grouping.
- Week-level comparisons.
- Post-launch filtering.

## 3.6 Refund Attribution

Refunds were associated with their original orders through parent-order identifiers.

This approach prevents refunds from being treated as unrelated transactions and supports more accurate financial attribution.

Refund amounts were considered separately from gross merchandise value when analysing net GMV and refund performance.

---

# 4. Data Quality and Validation

Data quality was checked before generating the final analytical outputs.

The finalization process successfully passed the following seven checks:

| Validation check | Result |
|---|---|
| Delivered order count | PASS |
| Duplicate delivered order IDs | PASS |
| Duplicate cleaned order IDs | PASS |
| Refund parent IDs available | PASS |
| Delivered timestamps present | PASS |
| Delivered GMV positive | PASS |
| Night flag valid | PASS |

These checks help establish that the cleaned dataset is suitable for the intended analysis.

## 4.1 Why Data Quality Matters

Data quality directly influences business decisions.

For example:

- Duplicate orders can inflate demand and revenue.
- Incorrect timestamp conversions can misclassify night and daytime activity.
- Missing refund relationships can distort contribution calculations.
- Invalid GMV values can produce misleading order economics.
- Incorrect night flags can affect hourly and city-level comparisons.

The validation results provide a baseline level of confidence in the prepared datasets.

They do not eliminate every possible source of analytical uncertainty. Results should still be interpreted within the limitations of the available data and methodology.

---

# 5. Overall Business Performance

## 5.1 Delivered Orders

The cleaned analytical dataset contains **316,981 delivered orders** across the observation period.

Delivered order count provides the foundation for measuring business activity.

However, total order volume alone does not determine whether the business is profitable. Order value, refunds, delivery costs and fixed operating costs must also be considered.

## 5.2 Net GMV by City

The following table presents the verified city-level net GMV results since the night-service launch.

| City | Net GMV |
|---|---:|
| Bengaluru | ₹3,21,23,771.74 |
| Mumbai | ₹2,91,64,027.49 |
| Gurugram | ₹1,70,17,372.66 |
| Hyderabad | ₹1,68,15,852.52 |

Bengaluru generated the highest net GMV among the four cities, followed by Mumbai.

Gurugram and Hyderabad recorded lower net GMV.

These results describe city-level business scale. They should not be interpreted as city-level profitability rankings because revenue and contribution are different financial measures.

A city can generate substantial GMV while still experiencing weak contribution after operating costs.

## 5.3 Night Order Share

Night orders account for **16.89% of delivered orders since launch**.

This indicates that the late-night service has established a measurable share of delivered-order activity.

The result suggests that customers are using the service during the targeted hours.

However, the commercial value of this demand depends on whether the resulting contribution covers the costs of maintaining night operations.

---

# 6. Night Versus Day Performance

The comparison between night and daytime operations highlights the differences in customer spending and delivery performance.

## 6.1 Average Order Value

| Period | Average Order Value |
|---|---:|
| Night | ₹475.08 |
| Day | ₹575.30 |

Night AOV is lower than daytime AOV.

This indicates that the average night transaction generates a smaller gross merchandise value than the average daytime transaction.

Lower basket values can make late-night delivery economics more challenging, particularly when operating costs remain relatively high.

Potential business responses include targeted basket incentives and minimum basket thresholds. These should be tested rather than introduced universally.

## 6.2 On-Time Delivery

| Period | On-Time Delivery |
|---|---:|
| Night | 80.31% |
| Day | 66.58% |

Night delivery has a higher on-time delivery rate than daytime delivery.

This is an important operational strength.

The result suggests that the night service is delivering comparatively reliable performance against promised delivery times.

The difference should be interpreted as an observed comparison, not proof that night operations are inherently more efficient. Demand levels, traffic, staffing and other operating conditions may differ between the two periods.

## 6.3 Contribution per Order

| Period | Contribution per Order |
|---|---:|
| Night | -₹24.36 |
| Day | ₹94.88 |

This is the most important finding from the profitability analysis.

Night operations generate negative contribution per order after fixed store costs, whereas daytime operations generate positive contribution.

The difference indicates that current night operations are not financially sustainable under the measured cost structure.

Increasing order volume without improving contribution could increase the total financial loss.

The business should therefore prioritize contribution improvement rather than treating order growth as the only success metric.

## 6.4 Night Fixed Store Costs

Total night fixed store costs are **₹20,60,800**.

These costs materially affect night contribution.

The existence of fixed costs means that low order density can create a significant financial burden even when operational service quality remains strong.

Management should evaluate whether store operating hours, staffing levels and rider availability are aligned with actual demand.

---

# 7. City-Level Profitability Analysis

City-level analysis is necessary because the overall night contribution figure can hide significant differences between operating markets.

## 7.1 Night Contribution per Order by City

| City | Night Contribution per Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

All four cities have negative night contribution per order under the measured cost structure.

However, the scale of the problem varies.

Bengaluru has the least negative contribution per order, followed by Mumbai.

Gurugram and Hyderabad have substantially weaker night economics.

## 7.2 Hyderabad

Hyderabad records the lowest night contribution per order at **-₹54.67**.

This makes it the highest-priority city for investigating night operating costs and demand efficiency.

Potential areas for investigation include:

- Store-level operating costs.
- Rider supply and utilization.
- Order density during night hours.
- Average basket size.
- Delivery distance and operational efficiency.
- Refund and service-quality patterns.

These are investigation areas, not established causes of the negative contribution.

## 7.3 Gurugram

Gurugram records night contribution of **-₹53.49 per order**.

Its result is close to Hyderabad's, indicating that the city also requires focused financial intervention.

The business should review whether its night operating model is appropriately sized for actual demand.

## 7.4 Mumbai and Bengaluru

Mumbai records night contribution of -₹12.34 per order, while Bengaluru records -₹4.69 per order.

Although both remain negative, their results are comparatively stronger.

These markets may be suitable for controlled optimization pilots, subject to store-level financial validation.

## 7.5 City-Level Recommendation

The business should not apply a single expansion or closure decision across all four cities.

Instead, it should use city-level contribution and store-level economics to determine where night operations should be retained, redesigned or restricted.

---

# 8. Customer Behaviour and Repeat Usage

## 8.1 Night Repeat Rate

The observed night repeat customer rate is **85.72%**.

This indicates that a substantial proportion of customers who used the night service placed more than one night order during the analysed period.

Repeat usage is an important indicator of customer engagement.

It suggests that night demand is not limited entirely to one-time usage.

However, repeat behaviour alone does not establish customer profitability or long-term retention.

A repeat customer may still generate negative contribution if order values and operating costs are unfavourable.

## 8.2 Customer Behaviour Implications

The high repeat rate provides an opportunity to develop more targeted retention strategies.

Potential initiatives include:

- Targeted offers for customers with repeat night activity.
- Basket-building incentives.
- Personalized recommendations.
- Customer segmentation by order frequency.
- Monitoring repeat contribution rather than repeat order count alone.

Any incentive programme should be evaluated using incremental contribution.

The objective should be to retain valuable customers without unnecessarily subsidizing transactions that would have occurred without an offer.

---

# 9. Refund Analysis

## 9.1 Night Versus Day Refund Rate

| Period | Refund Rate |
|---|---:|
| Night | 2.72% |
| Day | 1.81% |

The night refund rate is higher than the daytime refund rate.

This is an area requiring operational attention.

A higher refund rate can reduce realized revenue and negatively affect customer experience.

The difference does not establish the cause of refunds. Further analysis would be needed to determine whether refunds are associated with order accuracy, availability, delivery issues, cancellations or other factors.

## 9.2 Recommended Investigation

Management should examine:

1. Refund reasons by city and hour.
2. Refund frequency by store.
3. Refunds relative to delivered-order volume.
4. Customer-level repeat refunds.
5. Relationships between refunds and delivery performance.

Refunds should continue to be linked to their original orders so that financial attribution remains accurate.

---

# 10. Free-Delivery Experiment Analysis

## 10.1 Experiment Objective

The free-delivery experiment was intended to evaluate whether removing delivery fees could encourage additional night ordering.

The analysis compares night orders per assigned customer between the control and free-delivery treatment groups.

The denominator includes assigned customers, including customers who placed zero night orders.

This is important because measuring only customers who placed an order would exclude non-converting assigned users and distort the comparison.

## 10.2 Experiment Results

| Experiment Group | Night Orders per Assigned User |
|---|---:|
| Control | 0.6501 |
| Free delivery | 0.7467 |

The treatment group recorded a higher average number of night orders per assigned user.

The observed relative frequency lift is:

**14.85%**

This is a descriptive increase in order frequency.

## 10.3 Interpretation

The result indicates that free delivery is associated with higher night-order frequency among assigned customers.

However, higher order frequency does not automatically mean higher financial value.

Free delivery may increase order activity while reducing delivery-fee revenue or increasing subsidy costs.

The business must distinguish between:

- Additional order volume.
- Incremental customer conversion.
- Incremental GMV.
- Incremental contribution.
- Long-term customer retention.

The available frequency comparison alone does not establish that the treatment generated positive incremental profit.

## 10.4 Experiment Limitations

The result should not be treated as conclusive evidence for nationwide expansion.

Before making a scaling decision, management should evaluate:

- Incremental contribution per assigned user.
- Treatment and control conversion rates.
- Average order value.
- Delivery subsidy cost.
- Refund differences.
- Confidence intervals.
- Statistical significance.
- Possible novelty effects.
- Performance across individual cities.

The next experiment should be designed around financial outcomes rather than order frequency alone.

## 10.5 Experiment Recommendation

Retain the learning from the free-delivery experiment, but do not introduce the offer universally.

Instead, test targeted incentives and compare the resulting incremental contribution against an appropriate control group.

---

# 11. Operational Findings and Business Implications

The combined findings show that Zippto's night-service proposition has both strengths and weaknesses.

## 11.1 Operational Strengths

- Night orders represent 16.89% of delivered orders since launch.
- Night on-time delivery is higher than daytime performance.
- Night repeat customer rate is 85.72%.
- The free-delivery treatment shows a descriptive increase in night-order frequency.

These findings indicate that the service has customer demand and an operational foundation worth evaluating further.

## 11.2 Financial Challenges

- Night AOV is below daytime AOV.
- Night contribution per order is negative.
- Fixed store costs create a significant cost burden.
- Hyderabad and Gurugram have particularly weak contribution.
- Night refund rate exceeds the daytime refund rate.

These factors indicate that increasing night order volume without changing the underlying economics could worsen financial performance.

## 11.3 The Central Business Trade-Off

The decision is not simply whether customers want night delivery.

The evidence indicates that customers do use the service.

The more important question is whether Zippto can serve this demand at a cost structure that generates sustainable contribution.

Operational reliability and customer demand are necessary strengths, but they are not substitutes for profitability.

---

# 12. Business Recommendations

Based on the verified findings, the following actions are recommended.

## Recommendation 1: Avoid Broad Expansion

Do not expand the existing free-delivery night offer nationally or across all cities yet.

The current night contribution is negative, and the experiment's frequency lift does not establish positive incremental profitability.

Expansion should be conditional on stronger financial evidence.

## Recommendation 2: Prioritize Hyderabad and Gurugram

These cities have the weakest night contribution per order.

Management should conduct a focused review of store-level costs, staffing, rider supply, order density and basket economics.

Any operational redesign should be evaluated against contribution improvement.

## Recommendation 3: Use Targeted Basket Incentives

Instead of universal free delivery, test:

- Minimum basket thresholds.
- Selective delivery fees.
- Basket-building incentives.
- Targeted customer offers.
- City-specific promotional strategies.

The purpose should be to increase contribution rather than simply increase transaction count.

## Recommendation 4: Review Night Operating Hours

Evaluate whether store operating hours and staffing arrangements match actual demand.

Store-level demand and contribution should guide decisions about operating capacity.

The objective should be to reduce unnecessary fixed-cost exposure without damaging service quality.

## Recommendation 5: Improve Refund Performance

Investigate the higher night refund rate.

Identify recurring operational issues by city, store and hour before implementing corrective measures.

## Recommendation 6: Measure Incremental Contribution

Future experiments should use incremental contribution per assigned user as a primary business metric.

Order frequency, conversion and AOV should remain supporting metrics.

This will help management distinguish between activity growth and actual financial improvement.

## Recommendation 7: Require Stronger Evidence Before Scaling

Before expanding any night-delivery incentive, require:

- Positive incremental contribution.
- Appropriate confidence intervals.
- Statistical testing.
- Sufficient observation time.
- City-level validation.
- Consistent operational performance.

---

# 13. Risks, Limitations and Assumptions

## 13.1 Observation Period

The analysis reflects the available sixteen-week observation period and the post-launch period.

Results may change as customer behaviour, seasonality and operating conditions evolve.

## 13.2 City Coverage

The findings cover Bengaluru, Mumbai, Gurugram and Hyderabad.

They should not automatically be generalized to cities with different demand patterns or cost structures.

## 13.3 Experiment Interpretation

The observed 14.85% frequency lift is descriptive.

It should not be interpreted as a proven increase in profit or as conclusive evidence of long-term customer behaviour.

## 13.4 Cost Attribution

Contribution calculations depend on the available order-level and store-level cost allocations.

Changes in cost assumptions or allocation methodology may affect profitability results.

## 13.5 Refund Measurement

Refunds must remain correctly associated with original orders.

Incorrect attribution could distort net GMV and refund-rate calculations.

## 13.6 Data Privacy

The project uses prepared deployment datasets with pseudonymized identifiers.

Pseudonymization reduces direct exposure of original identifiers but does not guarantee complete anonymity.

Business-sensitive operational and financial information should still be shared appropriately.

## 13.7 Future Monitoring

The business should monitor night contribution, order density, AOV, refund rate, on-time delivery and repeat customer behaviour on an ongoing basis.

---

# 14. Technical Implementation and Deliverables

The project combines data preparation, SQL analysis, business interpretation, automated validation and an interactive dashboard.

## 14.1 Technology and Tools

The project uses:

- Python for data preparation and analysis.
- Pandas for data manipulation.
- SQL for business-question analysis.
- Streamlit for dashboard development.
- Plotly for interactive visualizations.
- Automated tests for data validation.
- Git and GitHub for version control and project publishing.

## 14.2 Dashboard

The interactive dashboard contains the following sections:

1. **Overview:** Executive-level business performance.
2. **Profitability:** Contribution and cost analysis.
3. **City Intelligence:** City-level performance comparison.
4. **Hourly Analytics:** Demand and performance by hour.
5. **Experiment Lab:** Treatment and control analysis.
6. **Customer Insights:** Repeat behaviour and customer trends.
7. **Data Explorer:** Analytical dataset exploration.

The dashboard provides a way to examine the results interactively rather than relying only on static report tables.

## 14.3 SQL Analysis

The SQL deliverable contains twelve business queries covering:

- Delivered-order volume.
- Net GMV by city.
- Night order share.
- Night versus day AOV.
- On-time delivery.
- Contribution per order.
- City-level night contribution.
- Repeat customer rate.
- Refund rate.
- Duplicate records removed.
- UTC timestamp source records.
- Experiment frequency lift.

**SQL file:** `sql/business_questions.sql`

## 14.4 Supporting Reports

The project includes the following analytical deliverables:

| Deliverable | Description |
|---|---|
| M1 | Data quality and cleaning |
| M2/M3 | Unit economics and business-question analysis |
| M4 | Experiment analysis |
| M6 | CFO decision memo |
| M7 | AI judgment and verification reflection |
| SQL | Twelve business analysis queries |
| Final report | Consolidated business findings and recommendations |

## 14.5 Automated Validation

The final project validation completed successfully.

**Data quality checks:** 7 passed.

**Automated tests:** 6 passed.

The tests provide a repeatable verification layer for key dataset assumptions and cleaning outcomes.

---

# 15. Final Business Conclusion

Zippto's midnight–4 AM service has demonstrated customer demand, strong repeat usage and comparatively high on-time delivery performance.

However, the financial results show that operational success has not yet translated into sustainable night profitability.

The negative night contribution per order, significant fixed store costs and city-level differences indicate that the current operating model needs refinement.

The free-delivery experiment provides an encouraging signal for order frequency, but it does not independently justify expansion.

The recommended path is to preserve the service's operational strengths while redesigning the commercial model.

Management should prioritize Hyderabad and Gurugram for cost and operating-model reviews, test more selective incentives, improve refund performance and evaluate future experiments using incremental contribution per assigned user.

**Final decision: Continue night delivery as a controlled, targeted optimization initiative. Do not pursue broad expansion until positive incremental contribution and statistically credible evidence support the business case.**

---

# 16. CFO Decision Memo — Zippto Night Owl

## Decision Requested

Whether to continue, expand, redesign or pause the midnight–4 AM delivery proposition.

## Recommendation

Do not expand the current free-delivery night offer nationally or across all cities yet.

Continue only as a controlled, targeted optimization pilot while redesigning unit economics, especially in Hyderabad and Gurugram.

## Evidence

Night orders account for 16.89% of delivered orders since launch.

Night AOV is ₹475.08 compared with ₹575.30 during the day. Night on-time delivery is 80.31%, above the daytime rate of 66.58%, and the night repeat rate is 85.72%.

However, night contribution is negative ₹24.36 per order after fixed store costs, compared with positive ₹94.88 during the day. Night fixed store costs total ₹20.61 lakh.

Hyderabad has the weakest city-level night contribution at negative ₹54.67 per order.

The free-delivery experiment shows a descriptive 14.85% increase in night orders per assigned user. However, higher frequency does not establish higher contribution or profitability.

## Proposed Actions

1. Retain operationally reliable service only where demand density supports the cost base.
2. Prioritize Hyderabad and Gurugram for store-hour, rider-supply and demand interventions.
3. Test targeted minimum basket values, selective delivery fees and basket incentives instead of universal free delivery.
4. Measure incremental contribution per assigned user, not only order volume.
5. Require confidence intervals and statistical significance before scaling.

## Key Risks

- Fixed store costs materially affect night profitability.
- Order-frequency lift does not establish profit lift.
- Weekly novelty effects may fade.
- Refunds must remain linked to original orders for financial attribution.
- Results are limited to the observed cities and time period.

## CFO Conclusion

Preserve the operational strengths of the night service, but make expansion conditional on positive incremental contribution and statistically credible evidence.

The business should optimize the existing proposition before committing additional resources to broad expansion.

---

# Appendix A: Key Metric Reference

| Metric | Verified value |
|---|---:|
| Total delivered orders | 316,981 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution per order | -₹24.36 |
| Day contribution per order | ₹94.88 |
| Night fixed store costs | ₹20,60,800 |
| Zero-order store-nights | 0 |
| Bengaluru night contribution | -₹4.69/order |
| Mumbai night contribution | -₹12.34/order |
| Gurugram night contribution | -₹53.49/order |
| Hyderabad night contribution | -₹54.67/order |
| Night repeat rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Duplicate order IDs removed | 3,702 |
| Exact duplicate rows | 1,133 |
| Raw UTC timestamp records | 102,224 |
| Control night orders per assigned user | 0.6501 |
| Free-delivery night orders per assigned user | 0.7467 |
| Descriptive frequency lift | 14.85% |

---

# Appendix B: Project File Structure

```text
zippto-night-owl-analytics/
│
├── dashboard/
│   ├── app.py
│   └── data/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── reports/
│   ├── M1_data_quality.md
│   ├── M2_M3_business_analysis.md
│   ├── M4_experiment_analysis.md
│   ├── M6_CFO_memo.md
│   ├── M7_AI_reflection.md
│   └── FINAL_SUBMISSION_REPORT.md
│
├── sql/
│   └── business_questions.sql
│
├── src/
├── tests/
├── requirements.txt
├── README.md
└── finalize_project.py
```

**End of Report**
