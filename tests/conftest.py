"""Shared fixtures.

Each test starts with an empty database in a temporary file and adds the data
it needs with ``add_customer`` and ``add_order``. The demo data in
``app/seed.py`` is never loaded here, so changing it does not break any test.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import main
from app.db import connect
from app.seed import SCHEMA


@pytest.fixture()
def db(tmp_path, monkeypatch):
    """Empty database (tables only) in a temporary file."""
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    with connect() as conn:
        conn.executescript(SCHEMA)


@pytest.fixture()
def client(db, monkeypatch):
    # On startup the app fills an empty database with the demo data. The
    # tables already exist, so skip that step and keep the database empty.
    monkeypatch.setattr(main, "init_db", lambda: None)
    with TestClient(main.app) as c:
        yield c


@pytest.fixture()
def add_customer(db):
    """Insert a customer and return its slug."""

    def _add_customer(slug: str, name: str | None = None) -> str:
        with connect() as conn:
            conn.execute(
                "INSERT INTO customers (slug, name) VALUES (?, ?)",
                (slug, name or slug.title()),
            )
        return slug

    return _add_customer


@pytest.fixture()
def add_order(db):
    """Insert an order and return it as ``GET /orders`` lists it.

    Every field has a default, so a test only sets the ones it cares about.
    The customer is created if it does not exist yet. Amounts are strings, as
    they come from billing. Ids are assigned by the database in insertion order.
    """

    def _add_order(
        *,
        customer: str = "cliente-de-prueba",
        status: str = "paid",
        amount: str = "100.00",
        created_at: str = "2026-01-15T10:00:00",
        priority: bool = False,
    ) -> dict:
        with connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO customers (slug, name) VALUES (?, ?)",
                (customer, customer.title()),
            )
            cursor = conn.execute(
                "INSERT INTO orders (customer, status, amount, created_at, priority)"
                " VALUES (?, ?, ?, ?, ?)",
                (customer, status, amount, created_at, int(priority)),
            )
            order_id = cursor.lastrowid
        return {
            "id": order_id,
            "customer": customer,
            "status": status,
            "amount": amount,
            "created_at": created_at,
            "priority": int(priority),
        }

    return _add_order
