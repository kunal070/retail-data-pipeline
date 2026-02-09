from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date


# ── POS Transaction ──
class POSItem(BaseModel):
    sku: str
    product_name: str
    category: str
    subcategory: str
    quantity: int
    unit_price: float
    discount: float
    total: float


class POSTransaction(BaseModel):
    transaction_id: str
    store_id: str
    register_id: str
    timestamp: datetime
    items: list[POSItem]
    payment_method: str
    customer_id: Optional[str] = None


# ── Inventory ──
class InventorySnapshot(BaseModel):
    snapshot_id: str
    warehouse_id: str
    timestamp: datetime
    sku: str
    quantity_on_hand: int
    quantity_reserved: int
    reorder_point: int
    last_restock_date: date


# ── Online Order ──
class OrderItem(BaseModel):
    sku: str
    product_name: str
    category: str
    quantity: int
    unit_price: float
    discount: float


class ShippingAddress(BaseModel):
    city: str
    state: str
    zip: str


class OnlineOrder(BaseModel):
    order_id: str
    customer_id: str
    order_date: datetime
    status: str
    items: list[OrderItem]
    shipping_address: ShippingAddress
    shipping_cost: float
    order_total: float


# ── Return ──
class Return(BaseModel):
    return_id: str
    original_order_id: str
    customer_id: str
    return_date: datetime
    sku: str
    quantity: int
    return_reason_text: str
    return_reason_category: Optional[str] = None
    refund_amount: float
