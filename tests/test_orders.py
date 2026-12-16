def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_list_orders_returns_all(client, add_order):
    orders = [add_order(), add_order(), add_order()]

    response = client.get("/orders")

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body, list)
    assert sorted(o["id"] for o in body) == [o["id"] for o in orders]


def test_filter_by_status(client, add_order):
    paid = [add_order(status="paid"), add_order(status="paid")]
    add_order(status="pending")
    add_order(status="shipped")

    response = client.get("/orders", params={"status": "paid"})

    assert response.status_code == 200
    assert sorted(o["id"] for o in response.json()) == [o["id"] for o in paid]


def test_get_order(client, add_order):
    order = add_order(customer="cliente-a", amount="1250.00")

    response = client.get(f"/orders/{order['id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["customer"] == "cliente-a"
    assert "high-value" in body["tags"]


def test_get_order_not_found(client, add_order):
    order = add_order()
    assert client.get(f"/orders/{order['id'] + 1}").status_code == 404


def test_order_tags_do_not_leak_between_requests(client, add_order):
    big = add_order(status="shipped", amount="1250.00", priority=True)
    small = add_order(status="paid", amount="120.00")

    client.get(f"/orders/{big['id']}")

    assert client.get(f"/orders/{small['id']}").json()["tags"] == ["paid"]


def test_frontend_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
