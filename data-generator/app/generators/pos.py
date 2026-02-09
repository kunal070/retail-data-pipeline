"""
POS Transaction Generator
- Weekday/weekend patterns
- Pareto distribution (top SKUs sell more)
- Intentional data quality issues (~2% null customer, ~1% dupes, ~0.5% negative qty)
"""

import random
from datetime import datetime, timedelta
from app.models.catalog import (
    PRODUCT_CATALOG, HIGH_VOLUME_SKUS, STORES,
    PAYMENT_METHODS
)


def _pick_product() -> dict:
    """80% chance of picking a high-volume SKU."""
    if random.random() < 0.80:
        sku_id = random.choice(HIGH_VOLUME_SKUS)
        return next(p for p in PRODUCT_CATALOG if p["sku"] == sku_id)
    return random.choice(PRODUCT_CATALOG)


def _generate_transaction_id(dt: datetime, index: int) -> str:
    return f"TXN-{dt.strftime('%Y%m%d')}-{index:05d}"


def generate_pos_transactions(
    start_date: datetime,
    end_date: datetime,
    daily_base: int = 300
) -> list[dict]:
    """Generate POS transactions for a date range."""
    transactions = []
    current = start_date
    global_index = 0

    while current <= end_date:
        weekday = current.weekday()

        # Weekend boost: 40-60% more sales
        if weekday >= 5:
            day_count = int(daily_base * random.uniform(1.4, 1.6))
        # Friday slight boost
        elif weekday == 4:
            day_count = int(daily_base * random.uniform(1.1, 1.3))
        else:
            day_count = int(daily_base * random.uniform(0.8, 1.1))

        # Holiday boost (simple: month=12 gets +50%)
        if current.month == 12:
            day_count = int(day_count * 1.5)

        for i in range(day_count):
            global_index += 1

            # Random time during store hours (8am - 10pm)
            hour = random.choices(
                range(8, 22),
                # Peak hours: lunch (12-1) and evening (5-7)
                weights=[2, 3, 4, 5, 8, 8, 5, 4, 5, 8, 9, 7, 5, 3],
                k=1
            )[0]
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            txn_time = current.replace(hour=hour, minute=minute, second=second)

            store = random.choice(STORES)
            num_items = random.choices([1, 2, 3, 4, 5], weights=[40, 30, 15, 10, 5], k=1)[0]

            items = []
            for _ in range(num_items):
                product = _pick_product()
                qty = random.choices([1, 2, 3, 4], weights=[60, 25, 10, 5], k=1)[0]

                # ~0.5% negative quantity (data quality issue)
                if random.random() < 0.005:
                    qty = -qty

                discount = 0.0
                if random.random() < 0.15:  # 15% of items have discount
                    discount = round(product["price"] * random.uniform(0.05, 0.25), 2)

                total = round(qty * product["price"] - discount, 2)

                items.append({
                    "sku": product["sku"],
                    "product_name": product["name"],
                    "category": product["category"],
                    "subcategory": product["subcategory"],
                    "quantity": qty,
                    "unit_price": product["price"],
                    "discount": discount,
                    "total": total,
                })

            # ~2% null customer_id
            customer_id = None if random.random() < 0.02 else f"CUST-{random.randint(1000, 9999)}"

            txn_id = _generate_transaction_id(txn_time, global_index)

            # ~1% duplicate transaction_id (data quality issue)
            if random.random() < 0.01 and len(transactions) > 10:
                txn_id = random.choice(transactions[-10:])["transaction_id"]

            transactions.append({
                "transaction_id": txn_id,
                "store_id": store["store_id"],
                "register_id": f"REG-{random.randint(1, 6):02d}",
                "timestamp": txn_time.isoformat() + "Z",
                "items": items,
                "payment_method": random.choice(PAYMENT_METHODS),
                "customer_id": customer_id,
            })

        current += timedelta(days=1)

    return transactions
