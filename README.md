# 🛒 Retail Data Pipeline

End-to-end retail analytics platform — ingesting multi-source retail data through REST APIs into Snowflake, transforming with dbt (medallion architecture), enriching return reasons with AI (LLM classification), and serving insights through an interactive Streamlit dashboard.

## Architecture

```
FastAPI (Mock APIs)  →  Python Ingestion  →  Snowflake Raw (VARIANT/JSON)
                                                    ↓
                                            dbt Staging (clean, dedup, type-cast)
                                                    ↓
                                            dbt Marts (star schema)
                                                    ↓
                                    ┌───────────────┴───────────────┐
                              AI Enrichment                  Streamlit Dashboard
                          (OpenRouter/Gemini)                  (6 analytics views)
                          classifies returns                        ↑
                                    └───────────────┬───────────────┘
                                              Snowflake Analytics
```

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Data Generation | FastAPI + Faker | 4 REST APIs simulating POS, inventory, orders, returns |
| Ingestion | Python (ADF-pattern) | Paginated API extraction → Snowflake VARIANT tables |
| Storage | Snowflake | Medallion architecture (Raw → Staging → Analytics) |
| Transformation | dbt | 11 models, 41 tests, staging + star schema |
| AI Enrichment | OpenRouter API (Gemini) | LLM classification of 900+ free-text return reasons |
| Dashboard | Streamlit + Plotly | 6 interactive analytics pages |
| Orchestration | Python / ADF (design) | End-to-end pipeline coordination |

## Key Metrics

| Metric | Value |
|--------|-------|
| Total records ingested | 112,642 |
| POS transactions | 68,228 |
| Online orders | 17,017 |
| Inventory snapshots | 26,496 |
| Returns (AI-classified) | 901 |
| dbt models | 11 (4 staging, 1 intermediate, 6 marts) |
| dbt tests | 41 (all passing) |
| Data quality rules applied | 6 (dedup, null handling, negative filtering, etc.) |
| AI classification categories | 5 (defective, sizing, shipping damage, changed mind, misleading) |

## Project Structure

```
retail-data-pipeline/
├── data-generator/              # FastAPI mock retail APIs
│   ├── app/
│   │   ├── main.py              # FastAPI app with 4 endpoints
│   │   ├── models/              # Pydantic schemas + product catalog
│   │   └── generators/          # Data generators (POS, inventory, orders, returns)
│   └── ingest.py                # API → Snowflake ingestion script
│
├── snowflake/
│   ├── setup/full_setup.sql     # Complete Snowflake DDL (databases, schemas, roles, tables)
│   └── teardown/cleanup.sql     # Teardown script
│
├── dbt_retail/                  # dbt transformation project
│   ├── models/
│   │   ├── staging/             # stg_pos_transactions, stg_inventory, stg_online_orders, stg_returns
│   │   ├── intermediate/        # int_unified_sales (POS + online merged)
│   │   └── marts/               # fact_sales, fact_returns_classified, dim_date/product/store/customer
│   ├── dbt_project.yml
│   └── profiles.yml             # Uses env vars (no hardcoded credentials)
│
├── ai-enrichment/
│   └── classify_returns.py      # LLM-powered return reason classification
│
├── dashboard/
│   └── app.py                   # Streamlit dashboard (6 pages)
│
├── adf/
│   └── pipeline-configs/        # ADF setup guide for production deployment
│
├── notebooks/
│   └── eda.ipynb                # Exploratory data analysis
│
├── orchestrate.py               # Master pipeline orchestration script
├── .env.example                 # Environment variable template
└── docs/                        # Architecture documentation
```

## Snowflake Architecture (Medallion)

```
RETAIL_RAW (Bronze)          RETAIL_STAGING (Silver)       RETAIL_ANALYTICS (Gold)
├── POS.TRANSACTIONS_RAW     └── CLEANED.stg_*             ├── MARTS.fact_sales
├── INVENTORY.SNAPSHOTS_RAW                                 ├── MARTS.fact_returns_classified
├── ORDERS.ONLINE_ORDERS_RAW                                ├── MARTS.dim_date
├── RETURNS.RETURNS_RAW                                     ├── MARTS.dim_product
└── METADATA.PIPELINE_RUNS                                  ├── MARTS.dim_store
                                                            └── MARTS.dim_customer
```

## dbt DAG (Lineage)

```
Sources (Raw)  →  Staging (clean/dedup)  →  Intermediate (unify)  →  Marts (star schema)

TRANSACTIONS_RAW  → stg_pos_transactions  ─┐
                                            ├─→ int_unified_sales ─→ fact_sales
ONLINE_ORDERS_RAW → stg_online_orders    ─┘                        → dim_product
                                                                    → dim_customer
SNAPSHOTS_RAW     → stg_inventory                                   → dim_date
                                                                    → dim_store
RETURNS_RAW       → stg_returns ──────────────────────────→ fact_returns_classified
                                                              (AI-enriched categories)
```

## Data Quality Rules (from EDA)

| # | Issue Found | dbt Fix Applied |
|---|-------------|-----------------|
| 1 | Duplicate transaction_ids (~1%) | `ROW_NUMBER()` dedup on transaction_id + sku |
| 2 | NULL customer_ids (~2%) | `COALESCE(customer_id, 'ANONYMOUS')` |
| 3 | Negative quantities (~0.5%) | `WHERE quantity > 0` filter |
| 4 | Inconsistent product names | SKU as key, latest name via `ROW_NUMBER()` |
| 5 | Negative inventory values (~0.5%) | Flag + `ABS()` corrected column |
| 6 | NULL return_reason_category | AI classification via OpenRouter API |

## AI Enrichment

Free-text return reasons like *"The stitching came apart after one wash"* are classified by Gemini (via OpenRouter) into actionable categories:

| Category | Count | % |
|----------|-------|---|
| defective_product | 198 | 22.0% |
| sizing_issue | 191 | 21.2% |
| damaged_in_shipping | 185 | 20.5% |
| changed_mind | 173 | 19.2% |
| misleading_listing | 154 | 17.1% |

## Dashboard Pages

1. **Overview** — KPIs, monthly revenue trend, customer segments, channel split
2. **Sales Trends** — Daily revenue, day-of-week patterns, weekend vs weekday
3. **Product Performance** — Top 15 products, category revenue, Pareto analysis
4. **Channel Comparison** — POS vs Online metrics, store ranking
5. **Return Analysis** — AI-classified return reasons, refund analysis
6. **Inventory Health** — Low stock alerts, data quality flags, warehouse breakdown

## Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/YOUR_USERNAME/retail-data-pipeline.git
cd retail-data-pipeline
cp .env.example .env
# Fill in your Snowflake + OpenRouter credentials in .env

# 2. Install dependencies
pip install -r requirements.txt
pip install dbt-snowflake

# 3. Setup Snowflake (run in Snowflake worksheet)
# Execute: snowflake/setup/full_setup.sql

# 4. Start API server
cd data-generator && uvicorn app.main:app --port 8000

# 5. Ingest data
python ingest.py

# 6. Run dbt
cd ../dbt_retail && dbt deps && dbt run && dbt test

# 7. AI enrichment
cd ../ai-enrichment && python classify_returns.py
cd ../dbt_retail && dbt run --select fact_returns_classified

# 8. Launch dashboard
cd ../dashboard && streamlit run app.py

# Or run everything at once:
cd .. && python orchestrate.py
```

## Author

**Kunal** — Data Analyst/Engineer

Built as a portfolio project demonstrating end-to-end data engineering capabilities.
