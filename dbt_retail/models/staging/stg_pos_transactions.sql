/*
    stg_pos_transactions
    - Flattens nested JSON items array
    - Casts all types from VARIANT
    - Deduplicates on transaction_id + sku
    - Filters negative quantities (EDA Finding #3)
    - Handles NULL customer_id (EDA Finding #2)
*/

WITH raw AS (
    SELECT
        raw_data:transaction_id::STRING     AS transaction_id,
        raw_data:store_id::STRING           AS store_id,
        raw_data:register_id::STRING        AS register_id,
        raw_data:timestamp::TIMESTAMP_NTZ   AS transaction_timestamp,
        raw_data:payment_method::STRING     AS payment_method,
        raw_data:customer_id::STRING        AS customer_id,
        raw_data:items                      AS items_array,
        _loaded_at
    FROM {{ source('raw_pos', 'TRANSACTIONS_RAW') }}
),

flattened AS (
    SELECT
        r.transaction_id,
        r.store_id,
        r.register_id,
        r.transaction_timestamp,
        r.payment_method,
        COALESCE(r.customer_id, 'ANONYMOUS')    AS customer_id,
        f.value:sku::STRING                      AS sku,
        f.value:product_name::STRING             AS product_name,
        f.value:category::STRING                 AS category,
        f.value:subcategory::STRING              AS subcategory,
        f.value:quantity::INT                    AS quantity,
        f.value:unit_price::DECIMAL(10,2)        AS unit_price,
        f.value:discount::DECIMAL(10,2)          AS discount,
        f.value:total::DECIMAL(10,2)             AS line_total,
        r._loaded_at
    FROM raw r,
    LATERAL FLATTEN(input => r.items_array) f
),

deduped AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY transaction_id, sku
            ORDER BY _loaded_at DESC
        ) AS _row_num
    FROM flattened
)

SELECT
    transaction_id,
    store_id,
    register_id,
    transaction_timestamp,
    payment_method,
    customer_id,
    sku,
    product_name,
    category,
    subcategory,
    quantity,
    unit_price,
    discount,
    line_total
FROM deduped
WHERE _row_num = 1
  AND quantity > 0
