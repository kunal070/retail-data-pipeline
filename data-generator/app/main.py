"""
Retail Data Generator API
Simulates 4 retail source systems with realistic data.

Run: uvicorn app.main:app --reload --port 8000
"""

from fastapi import FastAPI, Query
from datetime import datetime
import time

from app.generators.pos import generate_pos_transactions
from app.generators.inventory import generate_inventory_snapshots
from app.generators.orders import generate_online_orders
from app.generators.returns import generate_returns

app = FastAPI(
    title="Retail Data Generator API",
    description="Mock retail source systems for data pipeline project",
    version="1.0.0",
)

# ── Generate data on startup (6 months: Jul 2024 - Dec 2024) ──
print("Generating data... this may take a moment.")
start = time.time()

START_DATE = datetime(2024, 7, 1)
END_DATE = datetime(2024, 12, 31)

POS_DATA = generate_pos_transactions(START_DATE, END_DATE, daily_base=300)
INVENTORY_DATA = generate_inventory_snapshots(START_DATE, END_DATE)
ORDERS_DATA = generate_online_orders(START_DATE, END_DATE, daily_base=80)
RETURNS_DATA = generate_returns(ORDERS_DATA)

elapsed = round(time.time() - start, 2)
print(f"Data generated in {elapsed}s:")
print(f"  POS transactions: {len(POS_DATA):,}")
print(f"  Inventory snapshots: {len(INVENTORY_DATA):,}")
print(f"  Online orders: {len(ORDERS_DATA):,}")
print(f"  Returns: {len(RETURNS_DATA):,}")


# ── Helper: Paginate + Filter ──
def paginate(data: list, page: int, page_size: int, start_date: str = None, end_date: str = None, date_field: str = "timestamp", since_id: str = None, id_field: str = None) -> dict:
    filtered = data

    # Date filter
    if start_date:
        filtered = [r for r in filtered if r[date_field] >= start_date]
    if end_date:
        filtered = [r for r in filtered if r[date_field] <= end_date + "T23:59:59Z"]

    # Watermark filter (for incremental loads)
    if since_id and id_field:
        found = False
        watermarked = []
        for r in filtered:
            if found:
                watermarked.append(r)
            if r[id_field] == since_id:
                found = True
        if found:
            filtered = watermarked

    total = len(filtered)
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_data = filtered[start_idx:end_idx]

    return {
        "data": page_data,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_records": total,
            "total_pages": max(1, -(-total // page_size)),  # ceiling division
            "has_next": end_idx < total,
        }
    }


# ── Endpoints ──

@app.get("/")
def root():
    return {
        "service": "Retail Data Generator API",
        "endpoints": ["/api/v1/sales", "/api/v1/inventory", "/api/v1/orders", "/api/v1/returns"],
        "data_range": f"{START_DATE.date()} to {END_DATE.date()}",
        "record_counts": {
            "pos_transactions": len(POS_DATA),
            "inventory_snapshots": len(INVENTORY_DATA),
            "online_orders": len(ORDERS_DATA),
            "returns": len(RETURNS_DATA),
        }
    }


@app.get("/api/v1/sales")
def get_sales(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    start_date: str = Query(None, description="Filter: YYYY-MM-DD"),
    end_date: str = Query(None, description="Filter: YYYY-MM-DD"),
    since_id: str = Query(None, description="Watermark: return records after this transaction_id"),
):
    return paginate(POS_DATA, page, page_size, start_date, end_date, "timestamp", since_id, "transaction_id")


@app.get("/api/v1/inventory")
def get_inventory(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    start_date: str = Query(None),
    end_date: str = Query(None),
    warehouse_id: str = Query(None, description="Filter by warehouse"),
):
    data = INVENTORY_DATA
    if warehouse_id:
        data = [r for r in data if r["warehouse_id"] == warehouse_id]
    return paginate(data, page, page_size, start_date, end_date, "timestamp")


@app.get("/api/v1/orders")
def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    start_date: str = Query(None),
    end_date: str = Query(None),
    status: str = Query(None, description="Filter by order status"),
    since_id: str = Query(None, description="Watermark: return records after this order_id"),
):
    data = ORDERS_DATA
    if status:
        data = [r for r in data if r["status"] == status]
    return paginate(data, page, page_size, start_date, end_date, "order_date", since_id, "order_id")


@app.get("/api/v1/returns")
def get_returns(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
    start_date: str = Query(None),
    end_date: str = Query(None),
    classified: bool = Query(None, description="Filter: True=classified, False=unclassified"),
):
    data = RETURNS_DATA
    if classified is not None:
        if classified:
            data = [r for r in data if r["return_reason_category"] is not None]
        else:
            data = [r for r in data if r["return_reason_category"] is None]
    return paginate(data, page, page_size, start_date, end_date, "return_date")


# ── Health Check ──
@app.get("/health")
def health():
    return {"status": "healthy", "records_loaded": True}
