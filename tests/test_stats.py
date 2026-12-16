def test_customer_stats(client, add_order):
    add_order(customer="cliente-a", status="paid", amount="1500.00")
    add_order(customer="cliente-a", status="shipped", amount="50.00")

    response = client.get("/customers/cliente-a/stats")

    assert response.status_code == 200
    assert response.json() == {
        "customer": "cliente-a",
        "orders": 2,
        "total": 1550.0,
        "average": 775.0,
    }


def test_customer_stats_exclude_cancelled_orders(client, add_order):
    add_order(customer="cliente-a", status="paid", amount="100.00")
    add_order(customer="cliente-a", status="cancelled", amount="300.00")

    response = client.get("/customers/cliente-a/stats")

    assert response.json() == {"customer": "cliente-a", "orders": 1, "total": 100.0, "average": 100.0}


def test_customer_stats_ignore_other_customers(client, add_order):
    add_order(customer="cliente-a", status="paid", amount="100.00")
    add_order(customer="cliente-b", status="paid", amount="900.00")

    response = client.get("/customers/cliente-a/stats")

    assert response.json() == {"customer": "cliente-a", "orders": 1, "total": 100.0, "average": 100.0}


def test_unknown_customer(client, add_order):
    add_order(customer="cliente-a")
    assert client.get("/customers/nadie/stats").status_code == 404


def test_customer_without_orders(client, add_customer):
    add_customer("cliente-nuevo")

    response = client.get("/customers/cliente-nuevo/stats")

    assert response.status_code == 200
    assert response.json() == {"customer": "cliente-nuevo", "orders": 0, "total": 0, "average": 0}
