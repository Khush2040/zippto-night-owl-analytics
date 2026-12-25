-- ============================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- Complete SQL business analysis: Q1-Q12
-- SQL dialect: PostgreSQL
-- Launch date: 28 September 2026
-- Night definition: 00:00-03:59 IST
-- ============================================================

-- Q1: Total delivered orders across all 16 weeks.
SELECT COUNT(*) AS total_delivered_orders
FROM delivered_orders;


-- Q2: Net GMV by city since launch, ranked.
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


-- Q3: Night order share since launch.
SELECT
    COUNT(*) FILTER (WHERE hour_ist BETWEEN 0 AND 3) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE hour_ist BETWEEN 0 AND 3)
        / NULLIF(COUNT(*), 0), 2
    ) AS night_order_share_pct
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';


-- Q4: Average order value: night vs day.
SELECT
    CASE WHEN hour_ist BETWEEN 0 AND 3
         THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1
ORDER BY 1;


-- Q5: On-time delivery percentage: night vs day.
SELECT
    CASE WHEN hour_ist BETWEEN 0 AND 3
         THEN 'Night' ELSE 'Day' END AS period,
    COUNT(*) AS orders,
    ROUND(
        100.0 * AVG(
            CASE WHEN delivered_minutes <= promised_minutes
                 THEN 1.0 ELSE 0.0 END
        ), 2
    ) AS on_time_percentage
FROM delivered_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;


-- Q6: Contribution margin per order: night vs day.
-- Fixed cost includes every enabled store-night, including zero-order nights.
WITH refund_by_parent AS (
    SELECT parent_order_id, SUM(gmv) AS refund_gmv
    FROM refunds
    GROUP BY parent_order_id
),
order_economics AS (
    SELECT
        o.*,
        0.22 * (
            o.gmv + COALESCE(r.refund_gmv, 0) - o.discount
        ) + o.delivery_fee
        - CASE
            WHEN o.hour_ist BETWEEN 0 AND 3 THEN 58
            WHEN o.hour_ist IN (4, 5, 22, 23) THEN 42
            ELSE 34
          END
        - 7 AS variable_contribution
    FROM delivered_orders o
    LEFT JOIN refund_by_parent r
        ON o.order_id = r.parent_order_id
    WHERE o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),
period_metrics AS (
    SELECT
        CASE WHEN hour_ist BETWEEN 0 AND 3
             THEN 'Night' ELSE 'Day' END AS period,
        COUNT(*) AS orders,
        SUM(variable_contribution) AS variable_contribution
    FROM order_economics
    GROUP BY 1
),
night_fixed_cost AS (
    SELECT COALESCE(SUM(fixed_cost), 0) AS total_fixed_cost
    FROM store_night_cost_allocation
    WHERE night_date >= DATE '2026-09-28'
)
SELECT
    p.period,
    p.orders,
    ROUND(p.variable_contribution, 2) AS variable_contribution,
    ROUND(
        CASE WHEN p.period = 'Night'
             THEN f.total_fixed_cost ELSE 0 END, 2
    ) AS fixed_cost,
    ROUND(
        (
            p.variable_contribution
            - CASE WHEN p.period = 'Night'
                   THEN f.total_fixed_cost ELSE 0 END
        ) / NULLIF(p.orders, 0), 2
    ) AS contribution_per_order
FROM period_metrics p
CROSS JOIN night_fixed_cost f
ORDER BY p.period;

-- Q7: City with the lowest night contribution per order.
WITH refund_by_parent AS (
    SELECT parent_order_id, SUM(gmv) AS refund_gmv
    FROM refunds
    GROUP BY parent_order_id
),
night_orders AS (
    SELECT
        o.order_id,
        o.city,
        o.store_id,
        o.order_date_ist,
        0.22 * (
            o.gmv + COALESCE(r.refund_gmv, 0) - o.discount
        ) + o.delivery_fee
        - 58 - 7 AS variable_contribution
    FROM delivered_orders o
    LEFT JOIN refund_by_parent r
        ON o.order_id = r.parent_order_id
    WHERE o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND o.hour_ist BETWEEN 0 AND 3
),
fixed_by_city AS (
    SELECT city, SUM(fixed_cost) AS fixed_cost
    FROM store_night_cost_allocation
    WHERE night_date >= DATE '2026-09-28'
    GROUP BY city
)
SELECT
    n.city,
    COUNT(*) AS night_orders,
    ROUND(SUM(n.variable_contribution), 2) AS variable_contribution,
    ROUND(COALESCE(MAX(f.fixed_cost), 0), 2) AS fixed_cost,
    ROUND(
        (
            SUM(n.variable_contribution)
            - COALESCE(MAX(f.fixed_cost), 0)
        ) / NULLIF(COUNT(*), 0), 2
    ) AS contribution_per_night_order
FROM night_orders n
LEFT JOIN fixed_by_city f ON n.city = f.city
GROUP BY n.city
ORDER BY contribution_per_night_order ASC;


-- Q8: Night repeat customer rate.
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND hour_ist BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / NULLIF(COUNT(*), 0), 2
    ) AS night_repeat_rate_pct
FROM customer_night_orders;


-- Q9: Refund rate by original order period.
WITH refund_by_parent AS (
    SELECT parent_order_id, -SUM(gmv) AS refunded_gmv
    FROM refunds
    GROUP BY parent_order_id
)
SELECT
    CASE WHEN o.hour_ist BETWEEN 0 AND 3
         THEN 'Night' ELSE 'Day' END AS period,
    ROUND(
        100.0 * SUM(COALESCE(r.refunded_gmv, 0))
        / NULLIF(SUM(o.gmv), 0), 2
    ) AS refund_rate_pct
FROM delivered_orders o
LEFT JOIN refund_by_parent r
    ON o.order_id = r.parent_order_id
WHERE o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1;


-- Q10: Duplicate order rows removed during cleaning.
-- Requires the original raw orders table to be loaded as orders_raw.
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS unique_order_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM orders_raw;


-- Q11: Raw rows with UTC timestamps.
-- legacy_pos timestamps were supplied in UTC and converted to IST.
SELECT
    source_system,
    COUNT(*) AS utc_timestamp_rows
FROM orders_raw
WHERE LOWER(source_system) = 'legacy_pos'
GROUP BY source_system;


-- Q12: Experiment impact on night orders per assigned user and percentage lift.
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM delivered_orders
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND hour_ist BETWEEN 0 AND 3
    GROUP BY customer_id
),
experiment_results AS (
    SELECT
        a.customer_id,
        a.experiment_group,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM experiment_assignment a
    LEFT JOIN customer_night_orders n
        ON a.customer_id = n.customer_id
),
group_metrics AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders::numeric) AS orders_per_user
    FROM experiment_results
    GROUP BY experiment_group
),
comparison AS (
    SELECT
        MAX(CASE WHEN experiment_group = 'control'
                 THEN orders_per_user END) AS control_rate,
        MAX(CASE WHEN experiment_group = 'free_delivery'
                 THEN orders_per_user END) AS treatment_rate
    FROM group_metrics
)
SELECT
    g.experiment_group,
    g.assigned_users,
    g.total_night_orders,
    ROUND(g.orders_per_user, 4) AS night_orders_per_assigned_user,
    ROUND(
        100.0 * (c.treatment_rate - c.control_rate)
        / NULLIF(c.control_rate, 0), 2
    ) AS treatment_lift_pct
FROM group_metrics g
CROSS JOIN comparison c
ORDER BY g.experiment_group;

-- End of business questions.
