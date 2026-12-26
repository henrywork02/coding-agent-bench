"""Synthetic order storage and the existing listing query."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path

STATUSES = ("shipped", "pending", "cancelled")
ORDERS = (
    ("O-001", "2026-11-09T09:30:00Z", "shipped"),
    ("O-002", "2026-11-10T09:30:00Z", "shipped"),
    ("O-003", "2026-11-10T09:30:00Z", "shipped"),
    ("O-004", "2026-11-11T09:30:00Z", "pending"),
    ("O-005", "2026-11-11T09:30:00Z", "shipped"),
    ("O-006", "2026-11-12T09:30:00Z", "shipped"),
    ("O-007", "2026-11-12T09:30:00Z", "cancelled"),
    ("O-008", "2026-11-12T09:30:00Z", "shipped"),
    ("O-009", "2026-11-13T09:30:00Z", "shipped"),
    ("O-010", "2026-11-14T09:30:00Z", "shipped"),
    ("O-011", "2026-11-15T09:30:00Z", "shipped"),
)
LINES = (
    ("L-001", "O-001", '6" MUG, LARGE', 1, 1000, None),
    ("L-002", "O-002", "SKU-002", 1, 2000, None),
    ("L-003", "O-003", "SKU-003", 1, 3000, None),
    ("L-004", "O-004", "SKU-004", 1, 4000, None),
    ("L-005", "O-005", "SKU-005", 1, 5000, None),
    ("L-006A", "O-006", "SKU-006A", 2, 1000, None),
    ("L-006B", "O-006", "SKU-006B", 4, 1000, None),
    ("L-007", "O-007", "SKU-007", 1, 7000, None),
    ("L-008", "O-008", "SKU-008", 8, 1000, None),
    ("L-008-OLD", "O-008", "SKU-008-OLD", 1, 500, "L-008"),
    ("L-009", "O-009", "SKU-009", 1, 9000, None),
    ("L-010", "O-010", "SKU-010", 1, 10000, None),
    ("L-011", "O-011", "SKU-011", 1, 11000, None),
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
            order_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS order_lines (
            line_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            sku TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price INTEGER NOT NULL,
            replaced_by TEXT
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS dataset (
            id INTEGER PRIMARY KEY CHECK (id = 1)
        )""")
        if db.execute("INSERT OR IGNORE INTO dataset VALUES (1)").rowcount:
            db.executemany("INSERT INTO orders VALUES (?, ?, ?)", ORDERS)
            db.executemany("INSERT INTO order_lines VALUES (?, ?, ?, ?, ?, ?)", LINES)


def order_filters(status: str | None, start: date | None, end: date | None):
    clauses, params = [], []
    if status:
        clauses.append("o.status = ?")
        params.append(status)
    if start:
        clauses.append("substr(o.created_at, 1, 10) >= ?")
        params.append(start.isoformat())
    if end:
        clauses.append("substr(o.created_at, 1, 10) <= ?")
        params.append(end.isoformat())
    return clauses, params


def list_orders(status: str | None, start: date | None, end: date | None,
                page: int, page_size: int) -> dict:
    clauses, params = order_filters(status, start, end)
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    with connection() as db, db:
        db.execute("BEGIN")
        total = db.execute("SELECT COUNT(*) FROM orders AS o" + where, params).fetchone()[0]
        rows = db.execute(
            f"""
            -- 주문 합계는 대체되지 않은 품목만 더한다.
            SELECT o.order_id, o.created_at, o.status,
                   SUM(l.quantity * l.unit_price) AS total
            FROM orders AS o
            JOIN order_lines AS l
              ON l.order_id = o.order_id AND l.replaced_by IS NULL
            {where}
            GROUP BY o.order_id, o.created_at, o.status
            ORDER BY o.created_at DESC, o.order_id ASC
            LIMIT ? OFFSET ?
            """,
            [*params, page_size, (page - 1) * page_size],
        ).fetchall()
    return {"items": [dict(row) for row in rows], "total": total,
            "page": page, "page_size": page_size}
