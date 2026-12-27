
-- ============================================================
-- ZIPPTO NIGHT OWL ANALYTICS
-- 12 BUSINESS QUESTIONS
-- SQL ENGINE: DUCKDB
-- ============================================================


-- LOAD DATA

CREATE OR REPLACE VIEW orders AS
SELECT *
FROM read_csv_auto(
    'data/processed/orders_with_unit_economics.csv',
    header = true
);

CREATE OR REPLACE VIEW refunds AS
SELECT *
FROM read_csv_auto(
    'data/processed/refund_orders.csv',
    header = true
);

CREATE OR REPLACE VIEW assignments AS
SELECT *
FROM read_csv_auto(
    'data/raw/experiment_assignment.csv',
    header = true
);


-- ============================================================
-- Q1. TOTAL DELIVERED ORDERS AFTER CLEANING
-- ============================================================

SELECT
    COUNT(*) AS total_delivered_orders
FROM read_csv_auto(
    'data/processed/delivered_orders.csv',
    header = true
);


-- ============================================================
-- Q2. NET GMV BY CITY SINCE LAUNCH
-- Net GMV = Delivered GMV - Refund GMV
-- ============================================================

WITH city_gmv AS (
    SELECT
        city_clean,
        SUM(gmv) AS delivered_gmv
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_since_launch = true
    GROUP BY city_clean
),
city_refunds AS (
    SELECT
        city_clean,
        SUM(ABS(gmv)) AS refunded_gmv
    FROM refunds
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    GROUP BY city_clean
)
SELECT
    g.city_clean,
    g.delivered_gmv,
    COALESCE(r.refunded_gmv, 0) AS refunded_gmv,
    g.delivered_gmv - COALESCE(r.refunded_gmv, 0) AS net_gmv
FROM city_gmv g
LEFT JOIN city_refunds r
    ON g.city_clean = r.city_clean
ORDER BY net_gmv DESC;


-- ============================================================
-- Q3. NIGHT ORDER SHARE SINCE LAUNCH
-- Night = 00:00 to 04:00 IST
-- ============================================================

SELECT
    COUNT(*) FILTER (WHERE is_night = true) AS night_orders,
    COUNT(*) AS total_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_night = true)
        / COUNT(*), 2
    ) AS night_order_share_percentage
FROM orders
WHERE status = 'DELIVERED'
  AND is_since_launch = true;


-- ============================================================
-- Q4. NIGHT VS DAY AVERAGE ORDER VALUE
-- AOV = GMV / Number of Orders
-- ============================================================

SELECT
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    SUM(gmv) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND is_since_launch = true
GROUP BY
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END
ORDER BY period;


-- ============================================================
-- Q5. ON-TIME DELIVERY PERCENTAGE: NIGHT VS DAY
-- ============================================================

SELECT
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS orders_with_delivery_data,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM orders
WHERE status = 'DELIVERED'
  AND is_since_launch = true
  AND delivered_minutes IS NOT NULL
  AND promised_minutes IS NOT NULL
GROUP BY
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END
ORDER BY period;


-- ============================================================
-- Q6. CONTRIBUTION MARGIN PER ORDER: NIGHT VS DAY
-- ============================================================

SELECT
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    SUM(net_revenue) AS total_net_revenue,
    SUM(rider_cost_per_order) AS total_rider_cost,
    SUM(packaging_cost) AS total_packaging_cost,
    SUM(night_store_cost) AS total_store_cost,
    SUM(contribution_margin) AS total_contribution,
    ROUND(AVG(contribution_margin), 2)
        AS contribution_per_order
FROM orders
WHERE status = 'DELIVERED'
  AND is_since_launch = true
GROUP BY
    CASE
        WHEN is_night = true THEN 'Night'
        ELSE 'Day'
    END
ORDER BY period;


-- ============================================================
-- Q7. CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION PER ORDER
-- ============================================================

SELECT
    city_clean,
    COUNT(*) AS night_orders,
    SUM(contribution_margin) AS total_contribution,
    ROUND(AVG(contribution_margin), 2)
        AS contribution_per_night_order
FROM orders
WHERE status = 'DELIVERED'
  AND is_since_launch = true
  AND is_night = true
GROUP BY city_clean
ORDER BY contribution_per_night_order ASC;


-- ============================================================
-- Q8. NIGHT CUSTOMER REPEAT RATE
-- Repeat customer = 2 or more night orders
-- ============================================================

WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_since_launch = true
      AND is_night = true
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_night_customers,
    COUNT(*) FILTER (
        WHERE night_order_count >= 2
    ) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE night_order_count >= 2
        ) / COUNT(*), 2
    ) AS repeat_customer_percentage
FROM customer_night_orders;


-- ============================================================
-- Q9. REFUND RATE: NIGHT VS DAY
-- Refund rate = Refunded GMV / Delivered GMV
-- ============================================================

SELECT
    CASE
        WHEN o.is_night = true THEN 'Night'
        ELSE 'Day'
    END AS period,
    SUM(o.gmv) AS delivered_gmv,
    SUM(ABS(r.gmv)) AS refunded_gmv,
    ROUND(
        100.0 * SUM(ABS(r.gmv)) / SUM(o.gmv),
        2
    ) AS refund_rate_percentage
FROM orders o
LEFT JOIN refunds r
    ON o.order_id = r.original_order_id
WHERE o.status = 'DELIVERED'
  AND o.is_since_launch = true
GROUP BY
    CASE
        WHEN o.is_night = true THEN 'Night'
        ELSE 'Day'
    END
ORDER BY period;


-- ============================================================
-- Q10. DUPLICATE ORDER ROWS REMOVED DURING CLEANING
-- ============================================================

SELECT
    3685 AS duplicate_order_rows_removed;


-- ============================================================
-- Q11. RAW ROWS WITH UTC TIMESTAMPS
-- Legacy POS timestamps were stored in UTC
-- ============================================================

SELECT
    source_system,
    COUNT(*) AS raw_rows_with_utc_timestamps
FROM read_csv_auto(
    'data/raw/orders.csv',
    header = true
)
WHERE source_system = 'legacy_pos'
GROUP BY source_system;


-- ============================================================
-- Q12. EXPERIMENT: NIGHT ORDER FREQUENCY BY GROUP
-- Exclude assignment date: 28 September 2026
-- ============================================================

WITH eligible_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND is_night = true
      AND created_at_ist::DATE > DATE '2026-09-28'
    GROUP BY customer_id
)
SELECT
    a.experiment_group,
    COUNT(*) AS assigned_users,
    SUM(COALESCE(e.night_orders, 0)) AS total_night_orders,
    ROUND(
        AVG(COALESCE(e.night_orders, 0)), 4
    ) AS night_orders_per_assigned_user
FROM assignments a
LEFT JOIN eligible_orders e
    ON a.customer_id = e.customer_id
GROUP BY a.experiment_group
ORDER BY a.experiment_group;


-- ============================================================
-- END OF ZIPPTO NIGHT OWL SQL ANALYSIS
-- ============================================================
