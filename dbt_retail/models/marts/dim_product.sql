/*
    dim_product
    One row per SKU. Uses latest product name (handles inconsistent naming - EDA Finding #4).
*/

WITH product_data AS (
    SELECT
        sku,
        product_name,
        category,
        unit_price,
        order_date,
        ROW_NUMBER() OVER (
            PARTITION BY sku
            ORDER BY order_date DESC
        ) AS recency_rank
    FROM {{ ref('int_unified_sales') }}
),

product_stats AS (
    SELECT
        sku,
        MIN(unit_price)     AS min_price,
        MAX(unit_price)     AS max_price,
        COUNT(*)            AS total_units_sold
    FROM {{ ref('int_unified_sales') }}
    GROUP BY sku
),

latest AS (
    SELECT
        sku,
        product_name,
        category,
        unit_price AS current_price
    FROM product_data
    WHERE recency_rank = 1
)

SELECT
    l.sku,
    l.product_name,
    l.category,
    l.current_price,
    s.min_price,
    s.max_price,
    s.total_units_sold
FROM latest l
JOIN product_stats s ON l.sku = s.sku
