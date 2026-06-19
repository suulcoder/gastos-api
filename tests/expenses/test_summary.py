from fastapi.testclient import TestClient


def _create(client: TestClient, **kwargs):
    defaults = {
        "amount": 10.00,
        "category": "Comida",
        "description": "Test",
        "date": "2024-06-15",
    }
    return client.post("/api/v1/expenses", json={**defaults, **kwargs})


def test_summary_empty_db(client: TestClient):
    response = client.get("/api/v1/expenses/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0.0
    assert data["count"] == 0
    assert data["by_category"] == []


def test_summary_total_and_count(client: TestClient):
    _create(client, amount=30.00, category="Comida")
    _create(client, amount=20.00, category="Transporte")
    response = client.get("/api/v1/expenses/summary")
    data = response.json()
    assert data["total"] == 50.00
    assert data["count"] == 2


def test_summary_by_category_breakdown(client: TestClient):
    _create(client, amount=30.00, category="Comida")
    _create(client, amount=10.00, category="Comida")
    _create(client, amount=20.00, category="Transporte")
    response = client.get("/api/v1/expenses/summary")
    data = response.json()
    categories = {row["category"]: row for row in data["by_category"]}
    assert categories["Comida"]["total"] == 40.00
    assert categories["Comida"]["count"] == 2
    assert categories["Transporte"]["total"] == 20.00


def test_summary_filtered_by_category(client: TestClient):
    _create(client, amount=30.00, category="Comida")
    _create(client, amount=20.00, category="Transporte")
    response = client.get("/api/v1/expenses/summary?category=Comida")
    data = response.json()
    assert data["total"] == 30.00
    assert data["count"] == 1


def test_summary_invalid_date_range_returns_400(client: TestClient):
    response = client.get(
        "/api/v1/expenses/summary?date_from=2024-06-20&date_to=2024-06-10"
    )
    assert response.status_code == 400
