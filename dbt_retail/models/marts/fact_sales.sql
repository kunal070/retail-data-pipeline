/*
    fact_sales
    Grain: one row per order line item (POS + Online combined).
    Foreign keys to all dimension tables.
*/

SELECT
    {{ dbt_utils.generate_surrogate_key(['s.order_id', 's.sku', "s.order_date::STRING"]) }} AS sales_key,
    s.order_id,
    s.order_date::DATE              AS date_key,
    s.sku,
    s.store_id,
    s.customer_id,
    s.channel,
    s.quantity,
    s.unit_price,
    s.discount,
    s.line_total,
    (s.quantity * s.unit_price)     AS gross_amount,
    s.discount                      AS discount_amount,
    s.line_total                    AS net_amount
FROM {{ ref('int_unified_sales') }} s
