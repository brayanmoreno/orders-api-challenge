"""Data access for orders and customers."""

from __future__ import annotations

from app.db import connect

ORDER_COLUMNS = "id, customer, status, amount, created_at, priority"


def fetch_orders(status: str | None = None) -> list[dict]:
    """Return orders, optionally filtered by status."""
    base_sql = f"SELECT {ORDER_COLUMNS} FROM orders"
    sql = base_sql
    params: list = []

    if status:
        sql = base_sql + " WHERE status = ?"
        params.append(status)

    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def fetch_order(order_id: int) -> dict | None:
    with connect() as conn:
        row = conn.execute(
            f"SELECT {ORDER_COLUMNS} FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
    return dict(row) if row else None


def fetch_large_orders(min_amount: float) -> list[dict]:
    """Orders whose amount is greater than or equal to ``min_amount``."""
    with connect() as conn:
        rows = conn.execute(
            f"SELECT {ORDER_COLUMNS} FROM orders WHERE CAST(amount AS float) >= ? ORDER BY id",
            (min_amount,),
        ).fetchall()
    return [dict(r) for r in rows]


def customer_exists(slug: str) -> bool:
    with connect() as conn:
        row = conn.execute("SELECT 1 FROM customers WHERE slug = ?", (slug,)).fetchone()
    return row is not None


def fetch_customer_orders(slug: str) -> list[dict]:
    with connect() as conn:
        rows = conn.execute(
            f"SELECT {ORDER_COLUMNS} FROM orders WHERE customer = ? ORDER BY id", (slug,)
        ).fetchall()
    return [dict(r) for r in rows]
