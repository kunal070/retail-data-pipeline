/*
    dim_date
    Pre-generated date dimension covering full data range.
*/

WITH date_spine AS (
    SELECT
        DATEADD(day, SEQ4(), '2024-01-01')::DATE AS date_key
    FROM TABLE(GENERATOR(ROWCOUNT => 730))
)

SELECT
    date_key,
    YEAR(date_key)                                  AS year,
    QUARTER(date_key)                               AS quarter,
    MONTH(date_key)                                 AS month,
    MONTHNAME(date_key)                             AS month_name,
    WEEK(date_key)                                  AS week_of_year,
    DAY(date_key)                                   AS day_of_month,
    DAYOFWEEK(date_key)                             AS day_of_week,
    DAYNAME(date_key)                               AS day_name,
    CASE WHEN DAYOFWEEK(date_key) IN (0, 6)
         THEN TRUE ELSE FALSE END                   AS is_weekend,
    CASE WHEN date_key IN (
        '2024-01-01', '2024-02-19', '2024-03-29',
        '2024-05-27', '2024-07-01', '2024-07-04',
        '2024-09-02', '2024-10-14', '2024-11-28',
        '2024-11-29', '2024-12-25', '2024-12-26',
        '2025-01-01'
    ) THEN TRUE ELSE FALSE END                       AS is_holiday,
    CASE
        WHEN MONTH(date_key) IN (3,4,5) THEN 'Spring'
        WHEN MONTH(date_key) IN (6,7,8) THEN 'Summer'
        WHEN MONTH(date_key) IN (9,10,11) THEN 'Fall'
        ELSE 'Winter'
    END                                              AS season
FROM date_spine
