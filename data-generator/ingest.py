"""
Unit 5: Data Ingestion — API → Snowflake Raw
This script does exactly what ADF pipelines will do:
  1. Pull data from FastAPI endpoints (paginated)
  2. Load JSON into Snowflake VARIANT raw tables
  3. Track watermarks for incremental loads

Run: python ingest.py
Requires: FastAPI server running on localhost:8000
"""

import os
import json
import time
import requests
import snowflake.connector
from datetime import datetime
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

# ── Config ──
API_BASE = "http://localhost:8000"
SNOWFLAKE_CONFIG = {
    "account": os.getenv("SNOWFLAKE_ACCOUNT"),
    "user": os.getenv("SNOWFLAKE_USER"),
    "password": os.getenv("SNOWFLAKE_PASSWORD"),
    "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE", "RETAIL_LOAD_WH"),
    "role": os.getenv("SNOWFLAKE_ROLE", "ACCOUNTADMIN"),
}

# Source → Target mapping
SOURCES = [
    {
        "name": "pos_transactions",
        "endpoint": "/api/v1/sales",
        "target_db": "RETAIL_RAW",
        "target_schema": "POS",
        "target_table": "TRANSACTIONS_RAW",
        "page_size": 500,
    },
    {
        "name": "inventory",
        "endpoint": "/api/v1/inventory",
        "target_db": "RETAIL_RAW",
        "target_schema": "INVENTORY",
        "target_table": "SNAPSHOTS_RAW",
        "page_size": 500,
    },
    {
        "name": "online_orders",
        "endpoint": "/api/v1/orders",
        "target_db": "RETAIL_RAW",
        "target_schema": "ORDERS",
        "target_table": "ONLINE_ORDERS_RAW",
        "page_size": 500,
    },
    {
        "name": "returns",
        "endpoint": "/api/v1/returns",
        "target_db": "RETAIL_RAW",
        "target_schema": "RETURNS",
        "target_table": "RETURNS_RAW",
        "page_size": 500,
    },
]


def fetch_all_records(endpoint: str, page_size: int = 500) -> list[dict]:
    """Fetch all records from a paginated API endpoint."""
    records = []
    page = 1
    while True:
        resp = requests.get(
            f"{API_BASE}{endpoint}",
            params={"page": page, "page_size": page_size},
        )
        resp.raise_for_status()
        data = resp.json()
        records.extend(data["data"])
        if not data["pagination"]["has_next"]:
            break
        page += 1
    return records


def get_snowflake_connection():
    """Create Snowflake connection."""
    return snowflake.connector.connect(**SNOWFLAKE_CONFIG)


def load_to_snowflake(conn, records: list[dict], db: str, schema: str, table: str) -> int:
    """Load JSON records into Snowflake VARIANT table using corrected SELECT FROM VALUES syntax."""
    cursor = conn.cursor()
    full_table = f"{db}.{schema}.{table}"

    # Ensure table is ready for full load
    cursor.execute(f"TRUNCATE TABLE IF EXISTS {full_table}")

    batch_size = 100
    total_loaded = 0

    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        
        # Format each record as a string inside a tuple: ('{json_content}')
        values_list = []
        for record in batch:
            # Escape single quotes in JSON string for SQL safety
            json_str = json.dumps(record).replace("'", "''")
            values_list.append(f"('{json_str}')")

        # Correct Snowflake syntax: Wrap strings in PARSE_JSON during the SELECT
        insert_sql = f"""
        INSERT INTO {full_table} (raw_data)
        SELECT PARSE_JSON(column1)
        FROM VALUES {', '.join(values_list)}
        """
        
        cursor.execute(insert_sql)
        total_loaded += len(batch)

    cursor.close()
    return total_loaded


def update_watermark(conn, source_name: str, row_count: int, status: str):
    """Log load metadata to control table."""
    cursor = conn.cursor()
    # Note: Ensure RETAIL_RAW.METADATA.LOAD_WATERMARKS exists
    cursor.execute(
        f"""
        INSERT INTO {SNOWFLAKE_CONFIG['database'] if 'database' in SNOWFLAKE_CONFIG else 'RETAIL_RAW'}.METADATA.LOAD_WATERMARKS
            (source_name, last_loaded_id, last_loaded_at, row_count, status)
        VALUES (%s, %s, CURRENT_TIMESTAMP(), %s, %s)
        """,
        (source_name, f"full_load_{datetime.now().strftime('%Y%m%d_%H%M%S')}", row_count, status),
    )
    cursor.close()


def log_pipeline_run(conn, stage: str, status: str, records: int, duration: int, error: str = None):
    """Log pipeline run to monitoring table."""
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO RETAIL_RAW.METADATA.PIPELINE_RUNS
            (run_date, stage, status, records_loaded, duration_sec, error_message)
        VALUES (CURRENT_TIMESTAMP(), %s, %s, %s, %s, %s)
        """,
        (stage, status, records, duration, error),
    )
    cursor.close()


def main():
    print("=" * 60)
    print("RETAIL DATA PIPELINE — INGESTION")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Test API connectivity
    try:
        resp = requests.get(f"{API_BASE}/health")
        resp.raise_for_status()
        print(f"\n✅ API server healthy at {API_BASE}")
    except Exception as e:
        print(f"\n❌ API server not reachable: {e}")
        return

    # Connect to Snowflake
    try:
        conn = get_snowflake_connection()
        print(f"✅ Connected to Snowflake ({SNOWFLAKE_CONFIG['account']})")
    except Exception as e:
        print(f"\n❌ Snowflake connection failed: {e}")
        return

    pipeline_start = time.time()
    total_records = 0

    for source in SOURCES:
        print(f"\n{'─' * 50}")
        print(f"Loading: {source['name']}")
        print(f"  Target: {source['target_db']}.{source['target_schema']}.{source['target_table']}")

        source_start = time.time()
        status = "SUCCESS"
        error_msg = None
        row_count = 0

        try:
            print(f"  Fetching from API...", end=" ", flush=True)
            records = fetch_all_records(source["endpoint"], source["page_size"])
            print(f"got {len(records):,} records")

            print(f"  Loading into Snowflake...", end=" ", flush=True)
            row_count = load_to_snowflake(
                conn, records,
                source["target_db"],
                source["target_schema"],
                source["target_table"],
            )
            print(f"loaded {row_count:,} rows")

            update_watermark(conn, source["name"], row_count, "success")

        except Exception as e:
            status = "FAILED"
            error_msg = str(e)
            print(f"\n  ❌ ERROR: {e}")

        duration = int(time.time() - source_start)
        log_pipeline_run(conn, f"INGEST_{source['name'].upper()}", status, row_count, duration, error_msg)
        total_records += row_count

    pipeline_duration = int(time.time() - pipeline_start)
    print(f"\n{'=' * 60}")
    print(f"INGESTION COMPLETE | Total Loaded: {total_records:,} | Time: {pipeline_duration}s")
    print(f"{'=' * 60}")

    conn.close()


if __name__ == "__main__":
    main()