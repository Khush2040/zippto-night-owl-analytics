# M2 and M3 — Unit Economics and Business Questions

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
