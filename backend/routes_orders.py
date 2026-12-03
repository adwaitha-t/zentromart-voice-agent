"""Order lookup. Details are only returned after the customer is verified,
using the same two checks as the existing agent: last 4 digits of the
registered phone OR the delivery pincode."""
import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Customer, Order, OrderItem
from .schemas import VerifyRequest

router = APIRouter(prefix="/api/orders", tags=["orders"])

MAX_ATTEMPTS = 2          # same rule as order_lookup.py: one retry
LOCK_SECONDS = 15 * 60
_failures: dict[str, tuple[int, float]] = {}   # order_id -> (count, first_fail_time)


def _locked(order_id: str) -> bool:
    count, since = _failures.get(order_id, (0, 0.0))
    if count and time.time() - since > LOCK_SECONDS:
        _failures.pop(order_id, None)
        return False
    return count >= MAX_ATTEMPTS


def _record_failure(order_id: str):
    count, since = _failures.get(order_id, (0, time.time()))
    _failures[order_id] = (count + 1, since)


def _order_dict(order) -> dict:
    return {c.name: getattr(order, c.name) for c in order.__table__.columns}


@router.post("/verify")
def verify_and_get_order(body: VerifyRequest, db: Session = Depends(get_db)):
    if _locked(body.order_id):
        raise HTTPException(
            429,
            "Too many failed verification attempts. Order details cannot be "
            "shared. Please try again later or contact support.",
        )

    order = db.get(Order, body.order_id)
    customer = db.get(Customer, order.customer_id) if order else None

    ok = False
    if order and customer:
        if body.method == "phone_last4":
            ok = len(body.value) == 4 and body.value == "".join(
                ch for ch in (customer.phone or "") if ch.isdigit()
            )[-4:]
        else:
            ok = len(body.value) == 6 and body.value == order.delivery_pincode

    if not ok:
        # Same message whether the order exists or not: nothing is leaked.
        _record_failure(body.order_id)
        left = MAX_ATTEMPTS - _failures[body.order_id][0]
        raise HTTPException(
            403,
            "Verification failed or order not found."
            + (f" You have {left} attempt left." if left > 0 else
               " Order details cannot be shared."),
        )

    _failures.pop(body.order_id, None)
    items = db.scalars(
        select(OrderItem).where(OrderItem.order_id == order.order_id)
        .order_by(OrderItem.line_no)
    ).all()
    o = _order_dict(order)
    timeline = [t.strip() for t in (o.pop("timeline") or "").split(" ; ") if t.strip()]
    phone = "".join(ch for ch in (customer.phone or "") if ch.isdigit())

    return {
        "order": o,
        "timeline": timeline,
        "customer": {
            "customer_id": customer.customer_id,
            "name": customer.name,
            "email": customer.email,
            "phone_masked": "******" + phone[-4:],
            "city": customer.city,
            "state": customer.state,
            "is_plus": customer.is_plus,
        },
        "items": [
            {
                "line_no": i.line_no, "sku": i.sku, "title": i.title,
                "qty": i.qty, "unit_price_inr": i.unit_price_inr,
            }
            for i in items
        ],
    }
