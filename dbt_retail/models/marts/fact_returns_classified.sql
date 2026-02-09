/*
    fact_returns_classified
    Returns with AI-enriched classification.
    return_reason_category is NULL until Unit 8 (AI enrichment) runs.
*/

SELECT
    r.return_id,
    r.original_order_id,
    r.customer_id,
    r.return_date::DATE             AS date_key,
    r.sku,
    r.return_quantity,
    r.return_reason_text,
    r.return_reason_category,
    r.refund_amount,
    CASE
        WHEN r.return_reason_category IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS is_classified
FROM {{ ref('stg_returns') }} r
