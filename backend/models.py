"""Database tables. They mirror the CSV files in data/ so nothing is lost."""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Customer(Base):
    __tablename__ = "customers"
    customer_id = Column(String(16), primary_key=True)
    name = Column(String(100))
    phone = Column(String(32))
    email = Column(String(150))
    city = Column(String(80))
    state = Column(String(80))
    pincode = Column(String(8))
    is_plus = Column(Boolean)
    plus_since = Column(String(10))
    preferred_language = Column(String(10))
    created_at = Column(String(10))


class Product(Base):
    __tablename__ = "products"
    sku = Column(String(16), primary_key=True)
    title = Column(String(200))
    brand = Column(String(80))
    return_category = Column(String(40))
    price_inr = Column(Integer)
    fulfilled_by = Column(String(80))
    assured = Column(Boolean)
    warranty_months = Column(Integer)
    description = Column(Text)


class OrderItem(Base):
    __tablename__ = "order_items"
    order_id = Column(String(16), primary_key=True)
    line_no = Column(Integer, primary_key=True)
    sku = Column(String(16))
    title = Column(String(200))
    return_category = Column(String(40))
    qty = Column(Integer)
    unit_price_inr = Column(Integer)


# orders.csv has 50 columns. Every column is kept; only these are numbers,
# one is long text, everything else (IDs, dates, statuses) is short text.
_INT_COLS = {
    "delivery_attempts", "subtotal_inr", "coupon_discount_inr",
    "coupon_min_order_inr", "delivery_fee_inr", "cod_fee_inr", "total_inr",
    "contacts_last_7_days", "cancellation_refund_amount_inr",
    "rto_refund_amount_inr", "express_late_credit_inr", "return_line_no",
    "return_qty", "return_refund_amount_inr", "return_reverse_pickup_fee_inr",
    "damage_hours_after_delivery",
}
_ORDER_COLS = [
    "order_id", "customer_id", "placed_at", "status", "payment_method",
    "delivery_type", "delivery_pincode", "promised_date", "shipped_on",
    "delivered_on", "delivery_attempts", "subtotal_inr", "coupon_code",
    "coupon_discount_inr", "coupon_min_order_inr", "delivery_fee_inr",
    "cod_fee_inr", "total_inr", "contacts_last_7_days",
    "cancellation_refund_initiated_on", "cancellation_refund_method",
    "cancellation_refund_amount_inr", "cancellation_rrn",
    "rto_refund_initiated_on", "rto_refund_method", "rto_refund_amount_inr",
    "rto_rrn", "express_late_credit_inr", "express_late_credit_on",
    "return_sku", "return_line_no", "return_qty", "return_reason",
    "return_status", "return_requested_on", "return_pickup_on",
    "return_qc_passed_on", "return_refund_initiated_on",
    "return_refund_method", "return_refund_amount_inr",
    "return_refund_completed_on", "return_rrn",
    "return_reverse_pickup_fee_inr", "damage_sku", "damage_issue",
    "damage_reported_at", "damage_hours_after_delivery",
    "damage_photos_attached", "damage_status", "timeline",
]


def _order_column(name):
    if name in _INT_COLS:
        return Column(name, Integer)
    if name == "timeline":
        return Column(name, Text)
    if name == "order_id":
        return Column(name, String(16), primary_key=True)
    return Column(name, String(64))


Order = type(
    "Order",
    (Base,),
    {"__tablename__": "orders", **{c: _order_column(c) for c in _ORDER_COLS}},
)


class Ticket(Base):
    __tablename__ = "tickets"
    ticket_id = Column(String(16), primary_key=True)
    customer_id = Column(String(64), index=True)
    order_id = Column(String(64), index=True)
    issue = Column(Text, nullable=False)
    priority = Column(String(10), nullable=False, default="medium")
    status = Column(String(16), nullable=False, default="open", index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
