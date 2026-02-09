"""
Inventory Snapshot Generator
- Daily snapshots per SKU per warehouse
- Realistic stock levels with some negative values (data quality)
"""

import random
from datetime import datetime, timedelta
from app.models.catalog import PRODUCT_CATALOG, WAREHOUSES


def generate_inventory_snapshots(
    start_date: datetime,
    end_date: datetime,
) -> list[dict]:
    """Generate daily inventory snapshots for all SKUs across warehouses."""
    snapshots = []
    current = start_date
    snap_index = 0

    # Initialize stock levels per warehouse per SKU
    stock = {}
    for wh in WAREHOUSES:
        stock[wh["warehouse_id"]] = {}
        for product in PRODUCT_CATALOG:
            stock[wh["warehouse_id"]][product["sku"]] = random.randint(100, 500)

    while current <= end_date:
        for wh in WAREHOUSES:
            for product in PRODUCT_CATALOG:
                snap_index += 1
                sku = product["sku"]

                # Simulate daily consumption (sold) and occasional restock
                sold = random.randint(5, 30)
                stock[wh["warehouse_id"]][sku] -= sold

                # Restock if below reorder point
                reorder_point = random.randint(50, 150)
                last_restock = (current - timedelta(days=random.randint(1, 30))).strftime("%Y-%m-%d")

                if stock[wh["warehouse_id"]][sku] < reorder_point:
                    restock_qty = random.randint(200, 400)
                    stock[wh["warehouse_id"]][sku] += restock_qty
                    last_restock = current.strftime("%Y-%m-%d")

                qty_on_hand = stock[wh["warehouse_id"]][sku]

                # ~0.5% negative stock (data quality issue)
                if random.random() < 0.005:
                    qty_on_hand = -abs(qty_on_hand)

                reserved = random.randint(0, max(1, qty_on_hand // 10))

                snapshots.append({
                    "snapshot_id": f"INV-{current.strftime('%Y%m%d')}-{snap_index:05d}",
                    "warehouse_id": wh["warehouse_id"],
                    "timestamp": current.replace(hour=6, minute=0).isoformat() + "Z",
                    "sku": sku,
                    "quantity_on_hand": qty_on_hand,
                    "quantity_reserved": reserved,
                    "reorder_point": reorder_point,
                    "last_restock_date": last_restock,
                })

        current += timedelta(days=1)

    return snapshots
