def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_list_orders_returns_all(client):
    response = client.get("/orders")
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert len(body) == 16


def test_filter_by_status(client):
    response = client.get("/orders", params={"status": "paid"})
    assert response.status_code == 200
    statuses = {o["status"] for o in response.json()}
    assert statuses == {"paid"}


def test_filter_by_unknown_status_returns_empty(client):
    response = client.get("/orders", params={"status": "foo"})
    assert response.status_code == 200
    assert response.json() == []


def test_large_orders_default_threshold(client):
    ids = [o["id"] for o in client.get("/orders/large").json()]
    assert ids == [3, 9, 14]


def test_large_orders_includes_exact_boundary(client):
    ids = [o["id"] for o in client.get("/orders/large", params={"min_amount": 1500}).json()]
    assert ids == [9]


def test_large_orders_keeps_amount_as_string(client):
    orders = client.get("/orders/large").json()
    assert all(isinstance(o["amount"], str) for o in orders)


def test_large_orders_rejects_negative_amount(client):
    assert client.get("/orders/large", params={"min_amount": -1}).status_code == 422


def test_get_order(client):
    response = client.get("/orders/3")
    assert response.status_code == 200
    order = response.json()
    assert order["customer"] == "acme"
    assert "high-value" in order["tags"]


def test_build_tags_does_not_leak_between_calls():
    from app.services import build_tags

    order = {"priority": 0, "amount": "10.00", "status": "paid"}
    first = build_tags(order)
    second = build_tags(order)
    assert first == second == ["paid"]
    assert first is not second


def test_get_order_not_found(client):
    assert client.get("/orders/999").status_code == 404
