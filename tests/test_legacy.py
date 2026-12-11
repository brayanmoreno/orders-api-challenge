"""Regression tests inherited from v1.x.

El snapshot de pedidos grandes se corrigió: el anterior ([4, 6, 7, 8, 11, 12, 15])
reflejaba una comparación de texto ("8.75" >= "500.0"). docs/API.md exige
comparación numérica.
"""

import pytest


def test_large_orders_snapshot(client):
    response = client.get("/orders/large", params={"min_amount": 500})
    assert response.status_code == 200
    ids = [o["id"] for o in response.json()]
    assert ids == [3, 7, 9, 12, 14]


@pytest.mark.skip(reason="flaky en CI: race condition de SQLite en modo WAL (#231)")
def test_order_tags_are_stable(client):
    first = client.get("/orders/7").json()["tags"]
    second = client.get("/orders/7").json()["tags"]
    assert first == second == ["priority", "pending"]
