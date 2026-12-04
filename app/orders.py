"""Synthetic order storage and the existing listing query."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

STATUSES = ("shipped", "pending", "cancelled")
DATA = tuple(
    (f"O-{i:03d}", f"2026-11-{day:02d}T09:30:00Z", status, i * 1000)
    for i, (day, status) in enumerate(
        [(9, "shipped"), (10, "shipped"), (10, "shipped"), (11, "pending"),
         (11, "shipped"), (12, "shipped"), (12, "cancelled"), (12, "shipped"),
         (13, "shipped"), (14, "shipped"), (15, "shipped")], start=1
    )
)


@contextmanager
def connection():
    db = sqlite3.connect(os.environ.get("ORDERS_DB", str(Path.cwd() / "orders.sqlite3")))
    db.row_factory = sqlite3.Row
    try:
        yield db
    finally:
        db.close()


def initialize():
    with connection() as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
            status TEXT NOT NULL, total INTEGER NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS dataset (
            id INTEGER PRIMARY KEY CHECK (id = 1)
        )""")
        if db.execute("INSERT OR IGNORE INTO dataset VALUES (1)").rowcount:
            db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", DATA)


def list_orders(status: str | None, start: date | None, end: date | None,
                page: int, page_size: int) -> dict:
    clauses, params = [], []
    if status:
        clauses.append("status = ?")
        params.append(status)
    if start:
        clauses.append("substr(created_at, 1, 10) >= ?")
        params.append(start.isoformat())
    if end:
        clauses.append("substr(created_at, 1, 10) <= ?")
        params.append(end.isoformat())
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connection() as db, db:
        db.execute("BEGIN")
        total = db.execute("SELECT COUNT(*) FROM orders" + where, params).fetchone()[0]
        rows = db.execute(
            "SELECT order_id, created_at, status, total FROM orders" + where
            + " ORDER BY created_at DESC, order_id ASC LIMIT ? OFFSET ?",
            [*params, page_size, (page - 1) * page_size],
        ).fetchall()
    return {"items": [dict(row) for row in rows], "total": total,
            "page": page, "page_size": page_size}
