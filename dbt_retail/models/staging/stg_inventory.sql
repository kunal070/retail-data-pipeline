/*
    stg_inventory
    - Casts from VARIANT
    - Flags negative inventory (EDA Finding #5)
    - Provides corrected absolute value
*/

WITH raw AS (
    SELECT
        raw_data:snapshot_id::STRING          AS snapshot_id,
        raw_data:warehouse_id::STRING         AS warehouse_id,
        raw_data:timestamp::TIMESTAMP_NTZ     AS snapshot_timestamp,
        raw_data:sku::STRING                  AS sku,
        raw_data:quantity_on_hand::INT        AS quantity_on_hand,
        raw_data:quantity_reserved::INT       AS quantity_reserved,
        raw_data:reorder_point::INT           AS reorder_point,
        raw_data:last_restock_date::DATE      AS last_restock_date,
        _loaded_at
    FROM {{ source('raw_inventory', 'SNAPSHOTS_RAW') }}
)

SELECT
    snapshot_id,
    warehouse_id,
    snapshot_timestamp,
    sku,
    quantity_on_hand,
    quantity_reserved,
    reorder_point,
    last_restock_date,
    CASE WHEN quantity_on_hand < 0 THEN TRUE ELSE FALSE END     AS is_data_quality_flag,
    ABS(quantity_on_hand)                                        AS quantity_on_hand_corrected
FROM raw
