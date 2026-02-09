/*
    stg_returns
    - Casts from VARIANT
    - return_reason_category will be NULL (AI fills in Unit 8)
*/

SELECT
    raw_data:return_id::STRING              AS return_id,
    raw_data:original_order_id::STRING      AS original_order_id,
    raw_data:customer_id::STRING            AS customer_id,
    raw_data:return_date::TIMESTAMP_NTZ     AS return_date,
    raw_data:sku::STRING                    AS sku,
    raw_data:quantity::INT                  AS return_quantity,
    raw_data:return_reason_text::STRING     AS return_reason_text,
    raw_data:return_reason_category::STRING AS return_reason_category,
    raw_data:refund_amount::DECIMAL(10,2)   AS refund_amount,
    _loaded_at
FROM {{ source('raw_returns', 'RETURNS_RAW') }}
