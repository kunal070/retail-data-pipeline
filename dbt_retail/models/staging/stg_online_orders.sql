/*
    stg_online_orders
    - Flattens nested items array
    - Extracts shipping address components
    - Deduplicates on order_id + sku
*/

WITH raw AS (
    SELECT
        raw_data:order_id::STRING               AS order_id,
        raw_data:customer_id::STRING            AS customer_id,
        raw_data:order_date::TIMESTAMP_NTZ      AS order_date,
        raw_data:status::STRING                 AS order_status,
        raw_data:items                          AS items_array,
        raw_data:shipping_address:city::STRING   AS shipping_city,
        raw_data:shipping_address:state::STRING  AS shipping_state,
        raw_data:shipping_address:zip::STRING    AS shipping_zip,
        raw_data:shipping_cost::DECIMAL(10,2)    AS shipping_cost,
        raw_data:order_total::DECIMAL(10,2)      AS order_total,
        _loaded_at
    FROM {{ source('raw_orders', 'ONLINE_ORDERS_RAW') }}
),

flattened AS (
    SELECT
        r.order_id,
        r.customer_id,
        r.order_date,
        r.order_status,
        f.value:sku::STRING                AS sku,
        f.value:product_name::STRING       AS product_name,
        f.value:category::STRING           AS category,
        f.value:quantity::INT              AS quantity,
        f.value:unit_price::DECIMAL(10,2)  AS unit_price,
        f.value:discount::DECIMAL(10,2)    AS discount,
        r.shipping_city,
        r.shipping_state,
        r.shipping_zip,
        r.shipping_cost,
        r.order_total,
        r._loaded_at
    FROM raw r,
    LATERAL FLATTEN(input => r.items_array) f
),

deduped AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id, sku
            ORDER BY _loaded_at DESC
        ) AS _row_num
    FROM flattened
)

SELECT
    order_id,
    customer_id,
    order_date,
    order_status,
    sku,
    product_name,
    category,
    quantity,
    unit_price,
    discount,
    shipping_city,
    shipping_state,
    shipping_zip,
    shipping_cost,
    order_total
FROM deduped
WHERE _row_num = 1
