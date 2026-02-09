/*
    int_unified_sales
    Merges POS + Online orders into one common schema.
    This is the single source for fact_sales.
*/

WITH pos AS (
    SELECT
        transaction_id      AS order_id,
        store_id,
        transaction_timestamp AS order_date,
        sku,
        product_name,
        category,
        quantity,
        unit_price,
        discount,
        line_total,
        customer_id,
        'pos'               AS channel
    FROM {{ ref('stg_pos_transactions') }}
),

online AS (
    SELECT
        order_id,
        'ONLINE'            AS store_id,
        order_date,
        sku,
        product_name,
        category,
        quantity,
        unit_price,
        discount,
        (quantity * unit_price - discount) AS line_total,
        customer_id,
        'online'            AS channel
    FROM {{ ref('stg_online_orders') }}
    WHERE order_status != 'cancelled'
)

SELECT * FROM pos
UNION ALL
SELECT * FROM online
