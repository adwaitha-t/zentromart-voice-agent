import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Customer, Order, Ticket
from .schemas import TicketCreate, TicketUpdate

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


def _to_dict(t: Ticket) -> dict:
    return {
        "ticket_id": t.ticket_id,
        "customer_id": t.customer_id,
        "order_id": t.order_id,
        "issue": t.issue,
        "priority": t.priority,
        "status": t.status,
        "created_at": t.created_at.isoformat(timespec="seconds") if t.created_at else None,
        "updated_at": t.updated_at.isoformat(timespec="seconds") if t.updated_at else None,
    }


def create_ticket_record(db: Session, data: TicketCreate) -> Ticket:
    """Validate against the dataset and insert. Used by the API and chatbot."""
    if db.get(Customer, data.customer_id) is None:
        raise HTTPException(422, f"Customer {data.customer_id} was not found.")
    if data.order_id:
        order = db.get(Order, data.order_id)
        if order is None or order.customer_id != data.customer_id:
            raise HTTPException(
                422, "That order was not found for this customer."
            )
    ticket = Ticket(
        ticket_id="ZT-" + uuid.uuid4().hex[:8].upper(),
        customer_id=data.customer_id,
        order_id=data.order_id,
        issue=data.issue,
        priority=data.priority,
        status="open",
        created_at=datetime.now(),
    )
    db.add(ticket)
    db.commit()
    return ticket


@router.post("", status_code=201)
def create_ticket(body: TicketCreate, db: Session = Depends(get_db)):
    return _to_dict(create_ticket_record(db, body))


@router.get("")
def list_tickets(
    q: Optional[str] = Query(None, max_length=50, description="ticket ID or order ID"),
    status: Optional[str] = Query(None, pattern="^(open|in_progress|resolved|closed)$"),
    limit: int = Query(200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    stmt = select(Ticket).order_by(Ticket.created_at.desc()).limit(limit)
    if q and q.strip():
        term = q.strip()
        digits = "".join(ch for ch in term if ch.isdigit())
        conds = [Ticket.ticket_id.like(f"%{term.upper()}%")]
        if digits:
            conds.append(Ticket.order_id == digits)
        stmt = stmt.where(or_(*conds))
    if status:
        stmt = stmt.where(Ticket.status == status)
    return [_to_dict(t) for t in db.scalars(stmt).all()]


@router.patch("/{ticket_id}")
def update_ticket(ticket_id: str, body: TicketUpdate, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id.strip().upper())
    if ticket is None:
        raise HTTPException(404, "Ticket not found.")
    ticket.status = body.status
    ticket.updated_at = datetime.now()
    db.commit()
    return _to_dict(ticket)
