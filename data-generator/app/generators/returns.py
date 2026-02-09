"""
Returns Generator
- ~5-8% return rate on delivered orders
- Free text return reasons (for AI classification later)
- return_reason_category is always NULL (AI fills this)
"""

import random
from datetime import datetime, timedelta
from app.models.catalog import RETURN_REASON_TEXTS


def generate_returns(
    delivered_orders: list[dict],
    return_rate: float = 0.07,
) -> list[dict]:
    """Generate returns from delivered online orders."""
    returns = []
    ret_index = 0

    delivered = [o for o in delivered_orders if o["status"] == "delivered"]

    num_returns = int(len(delivered) * return_rate)
    selected_orders = random.sample(delivered, min(num_returns, len(delivered)))

    for order in selected_orders:
        ret_index += 1

        # Return happens 3-21 days after order
        order_date = datetime.fromisoformat(order["order_date"].replace("Z", ""))
        return_date = order_date + timedelta(days=random.randint(3, 21))

        # Pick a random item from the order to return
        item = random.choice(order["items"])

        returns.append({
            "return_id": f"RET-{return_date.strftime('%Y%m%d')}-{ret_index:04d}",
            "original_order_id": order["order_id"],
            "customer_id": order["customer_id"],
            "return_date": return_date.isoformat() + "Z",
            "sku": item["sku"],
            "quantity": 1,
            "return_reason_text": random.choice(RETURN_REASON_TEXTS),
            "return_reason_category": None,  # AI will classify this
            "refund_amount": item["unit_price"],
        })

    return returns
