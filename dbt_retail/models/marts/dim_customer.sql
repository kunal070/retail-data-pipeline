/*
    dim_customer
    One row per customer with lifetime metrics and segment.
*/

WITH customer_metrics AS (
    SELECT
        customer_id,
        MIN(order_date)::DATE       AS first_purchase_date,
        MAX(order_date)::DATE       AS last_purchase_date,
        COUNT(DISTINCT order_id)    AS total_orders,
        SUM(quantity)               AS total_items_purchased,
        SUM(line_total)             AS lifetime_value,
        COUNT(DISTINCT channel)     AS channels_used
    FROM {{ ref('int_unified_sales') }}
    GROUP BY customer_id
)

SELECT
    customer_id,
    first_purchase_date,
    last_purchase_date,
    DATEDIFF(day, first_purchase_date, last_purchase_date) AS customer_tenure_days,
    total_orders,
    total_items_purchased,
    ROUND(lifetime_value, 2)        AS lifetime_value,
    ROUND(lifetime_value / NULLIF(total_orders, 0), 2) AS avg_order_value,
    channels_used,
    CASE
        WHEN lifetime_value >= 500  THEN 'Gold'
        WHEN lifetime_value >= 200  THEN 'Silver'
        ELSE 'Bronze'
    END AS customer_segment
FROM customer_metrics
