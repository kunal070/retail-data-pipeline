"""
Online Orders Generator
- Different schema from POS (has shipping, status)
- Lower volume than POS (~30% of total)
"""

import random
from datetime import datetime, timedelta
from app.models.catalog import (
    PRODUCT_CATALOG, HIGH_VOLUME_SKUS, ORDER_STATUSES, CITIES
)


def _pick_product() -> dict:
    if random.random() < 0.80:
        sku_id = random.choice(HIGH_VOLUME_SKUS)
        return next(p for p in PRODUCT_CATALOG if p["sku"] == sku_id)
    return random.choice(PRODUCT_CATALOG)


def generate_online_orders(
    start_date: datetime,
    end_date: datetime,
    daily_base: int = 80
) -> list[dict]:
    """Generate online orders for a date range."""
    orders = []
    current = start_date
    global_index = 0

    while current <= end_date:
        weekday = current.weekday()

        # Online gets slight weekday boost (people shop at work)
        if weekday < 5:
            day_count = int(daily_base * random.uniform(1.0, 1.2))
        else:
            day_count = int(daily_base * random.uniform(0.7, 1.0))

        # Holiday boost
        if current.month == 12:
            day_count = int(day_count * 1.8)

        for i in range(day_count):
            global_index += 1

            hour = random.randint(0, 23)  # Online = 24/7
            minute = random.randint(0, 59)
            order_time = current.replace(hour=hour, minute=minute, second=random.randint(0, 59))

            num_items = random.choices([1, 2, 3], weights=[50, 35, 15], k=1)[0]

            items = []
            subtotal = 0.0
            for _ in range(num_items):
                product = _pick_product()
                qty = random.choices([1, 2], weights=[75, 25], k=1)[0]

                discount = 0.0
                if random.random() < 0.20:  # Online has more discounts
                    discount = round(product["price"] * random.uniform(0.05, 0.30), 2)

                line_total = round(qty * product["price"] - discount, 2)
                subtotal += line_total

                items.append({
                    "sku": product["sku"],
                    "product_name": product["name"],
                    "category": product["category"],
                    "quantity": qty,
                    "unit_price": product["price"],
                    "discount": discount,
                })

            city_info = random.choice(CITIES)
            shipping_cost = round(random.choice([0.0, 5.99, 9.99, 12.99]), 2)

            # Status distribution: mostly delivered for past orders
            if (end_date - order_time).days > 7:
                status = random.choices(
                    ORDER_STATUSES,
                    weights=[5, 5, 80, 10],  # mostly delivered
                    k=1
                )[0]
            else:
                status = random.choices(
                    ORDER_STATUSES,
                    weights=[30, 40, 20, 10],  # recent = more pending/shipped
                    k=1
                )[0]

            orders.append({
                "order_id": f"ORD-{order_time.strftime('%Y%m%d')}-{global_index:05d}",
                "customer_id": f"CUST-{random.randint(1000, 9999)}",
                "order_date": order_time.isoformat() + "Z",
                "status": status,
                "items": items,
                "shipping_address": {
                    "city": city_info["city"],
                    "state": city_info["state"],
                    "zip": city_info["zip"],
                },
                "shipping_cost": shipping_cost,
                "order_total": round(subtotal + shipping_cost, 2),
            })

        current += timedelta(days=1)

    return orders
