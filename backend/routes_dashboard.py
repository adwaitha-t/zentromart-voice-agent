from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Customer, Order, Ticket

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(db: Session = Depends(get_db)):
    count = lambda col: db.scalar(select(func.count()).select_from(col))  # noqa: E731
    by_status = dict(
        db.execute(select(Ticket.status, func.count()).group_by(Ticket.status)).all()
    )
    return {
        "total_orders": count(Order),
        "total_customers": count(Customer),
        "total_tickets": count(Ticket),
        "open_tickets": by_status.get("open", 0),
        "tickets_by_status": by_status,
    }
