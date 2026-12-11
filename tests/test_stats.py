def test_customer_stats(client):
    response = client.get("/customers/umbrella/stats")
    assert response.status_code == 200
    assert response.json() == {
        "customer": "umbrella",
        "orders": 2,
        "total": 1550.0,
        "average": 775.0,
    }


def test_unknown_customer(client):
    assert client.get("/customers/nobody/stats").status_code == 404


def test_stats_with_only_cancelled_orders():
    from app.services import customer_stats

    orders = [{"status": "cancelled", "amount": "300.00"}]
    assert customer_stats(orders) == {"orders": 0, "total": 0, "average": 0}


def test_customer_without_orders(client):
    response = client.get("/customers/hooli/stats")
    assert response.status_code == 200
    assert response.json() == {"customer": "hooli", "orders": 0, "total": 0, "average": 0}
