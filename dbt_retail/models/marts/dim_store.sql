/*
    dim_store
    Static store dimension. One row per store + online channel.
*/

WITH stores AS (
    SELECT column1 AS store_id, column2 AS store_name, column3 AS store_type, column4 AS region
    FROM VALUES
        ('STR-001', 'Downtown Toronto',   'physical', 'Greater Toronto Area'),
        ('STR-002', 'Scarborough East',    'physical', 'Greater Toronto Area'),
        ('STR-003', 'Mississauga West',    'physical', 'Greater Toronto Area'),
        ('STR-004', 'North York Central',  'physical', 'Greater Toronto Area'),
        ('STR-005', 'Brampton South',      'physical', 'Greater Toronto Area'),
        ('ONLINE',  'E-Commerce',          'online',   'All Regions')
)

SELECT * FROM stores
