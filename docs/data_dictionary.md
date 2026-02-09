# Data Dictionary

## RETAIL_ANALYTICS.MARTS — Star Schema

### fact_sales
| Column | Type | Description |
|--------|------|-------------|
| sales_key | STRING | Surrogate key (hash of order_id + sku + date) |
| order_id | STRING | Transaction/order identifier |
| date_key | DATE | FK → dim_date |
| sku | STRING | FK → dim_product |
| store_id | STRING | FK → dim_store |
| customer_id | STRING | FK → dim_customer |
| channel | STRING | 'pos' or 'online' |
| quantity | INT | Units purchased |
| unit_price | DECIMAL(10,2) | Price per unit |
| discount | DECIMAL(10,2) | Discount applied |
| line_total | DECIMAL(10,2) | Net line amount |
| gross_amount | DECIMAL(10,2) | quantity × unit_price |
| discount_amount | DECIMAL(10,2) | Total discount |
| net_amount | DECIMAL(10,2) | Final amount after discount |

### fact_returns_classified
| Column | Type | Description |
|--------|------|-------------|
| return_id | STRING | Unique return identifier |
| original_order_id | STRING | Original order/transaction |
| customer_id | STRING | Customer who returned |
| date_key | DATE | Return date |
| sku | STRING | Product returned |
| return_quantity | INT | Units returned |
| return_reason_text | STRING | Free-text reason from customer |
| return_reason_category | STRING | AI-classified category |
| refund_amount | DECIMAL(10,2) | Amount refunded |
| is_classified | BOOLEAN | TRUE if AI has classified |

### dim_date
| Column | Type | Description |
|--------|------|-------------|
| date_key | DATE | Primary key |
| year, quarter, month | INT | Date parts |
| month_name, day_name | STRING | Labels |
| day_of_week, day_of_month | INT | Day identifiers |
| week_of_year | INT | ISO week |
| is_weekend | BOOLEAN | Saturday/Sunday |
| is_holiday | BOOLEAN | Major holidays |
| season | STRING | Spring/Summer/Fall/Winter |

### dim_product
| Column | Type | Description |
|--------|------|-------------|
| sku | STRING | Primary key |
| product_name | STRING | Latest canonical name |
| category | STRING | Product category |
| current_price | DECIMAL(10,2) | Most recent price |
| min_price, max_price | DECIMAL(10,2) | Price range |
| total_units_sold | INT | Lifetime units |

### dim_store
| Column | Type | Description |
|--------|------|-------------|
| store_id | STRING | Primary key (STR-001..005, ONLINE) |
| store_name | STRING | Display name |
| store_type | STRING | 'physical' or 'online' |
| region | STRING | Geographic region |

### dim_customer
| Column | Type | Description |
|--------|------|-------------|
| customer_id | STRING | Primary key |
| first_purchase_date | DATE | Earliest order |
| last_purchase_date | DATE | Most recent order |
| customer_tenure_days | INT | Days between first/last |
| total_orders | INT | Lifetime order count |
| total_items_purchased | INT | Lifetime units |
| lifetime_value | DECIMAL(10,2) | Total spend |
| avg_order_value | DECIMAL(10,2) | LTV / orders |
| channels_used | INT | 1 or 2 (POS, online) |
| customer_segment | STRING | Gold (≥$500) / Silver (≥$200) / Bronze |
