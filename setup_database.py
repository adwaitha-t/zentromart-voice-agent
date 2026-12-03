"""One-time setup: creates the tables in SQL Server and loads the CSV dataset.

Run from the project root:   python setup_database.py
Safe to run again: existing rows are left alone (nothing is duplicated).
The database itself (ZentroMart) must already exist - see README_FULLSTACK.md.
"""
import csv
from datetime import datetime
from pathlib import Path

from sqlalchemy import Boolean, Integer, inspect, select, func

from backend.database import SessionLocal, engine
from backend.models import (Base, Customer, Order, OrderItem, Product, Ticket)

DATA = Path(__file__).parent / "data"


def convert(column, value):
    value = (value or "").strip()
    if value == "":
        return None
    if isinstance(column.type, Boolean):
        return value == "True"
    if isinstance(column.type, Integer):
        return int(float(value))
    return value


def load_table(db, model, filename):
    existing = db.scalar(select(func.count()).select_from(model))
    if existing:
        print(f"  {model.__tablename__}: already has {existing} rows, skipped")
        return
    cols = {c.name: c for c in model.__table__.columns}
    with open(DATA / filename, encoding="utf-8", newline="") as fh:
        rows = [
            model(**{k: convert(cols[k], v) for k, v in row.items() if k in cols})
            for row in csv.DictReader(fh)
        ]
    db.add_all(rows)
    db.commit()
    print(f"  {model.__tablename__}: loaded {len(rows)} rows")


def load_existing_tickets(db):
    """Imports tickets the old command-line agent saved in created_tickets.csv."""
    path = DATA / "created_tickets.csv"
    if not path.exists():
        return
    added = 0
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tid = row["ticket_id"].strip()
            if not tid or db.get(Ticket, tid):
                continue
            try:
                created = datetime.fromisoformat(row["created_at"])
            except ValueError:
                created = datetime.now()
            db.add(Ticket(
                ticket_id=tid, customer_id=row["customer_id"].strip() or None,
                order_id=row["order_id"].strip() or None,
                issue=row["issue"].strip() or "(no description)",
                priority=row["priority"].strip() or "medium",
                status=row["status"].strip() or "open", created_at=created,
            ))
            added += 1
    db.commit()
    print(f"  tickets: imported {added} from created_tickets.csv")


def main():
    print("Connecting to the database...")
    with engine.connect():
        pass
    Base.metadata.create_all(engine)  # only creates tables that are missing
    print("Tables ready:", ", ".join(inspect(engine).get_table_names()))
    with SessionLocal() as db:
        load_table(db, Customer, "customers.csv")
        load_table(db, Product, "products.csv")
        load_table(db, Order, "orders.csv")
        load_table(db, OrderItem, "order_items.csv")
        load_existing_tickets(db)
    print("Done.")


if __name__ == "__main__":
    main()
