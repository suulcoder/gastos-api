from fastapi.testclient import TestClient


def _create(client: TestClient, **kwargs):
    defaults = {
        "amount": 10.00,
        "category": "Comida",
        "description": "Test",
        "date": "2024-06-15",
    }
    return client.post("/api/v1/expenses", json={**defaults, **kwargs})


def test_list_all_expenses(client: TestClient):
    _create(client, category="Comida")
    _create(client, category="Transporte")
    response = client.get("/api/v1/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_by_category(client: TestClient):
    _create(client, category="Comida")
    _create(client, category="Transporte")
    response = client.get("/api/v1/expenses?category=Comida")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "Comida"


def test_filter_by_date_from(client: TestClient):
    _create(client, date="2024-06-10")
    _create(client, date="2024-06-20")
    response = client.get("/api/v1/expenses?date_from=2024-06-15")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["date"] == "2024-06-20"


def test_filter_by_date_to(client: TestClient):
    _create(client, date="2024-06-10")
    _create(client, date="2024-06-20")
    response = client.get("/api/v1/expenses?date_to=2024-06-15")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["date"] == "2024-06-10"


def test_filter_date_range(client: TestClient):
    _create(client, date="2024-06-01")
    _create(client, date="2024-06-15")
    _create(client, date="2024-06-30")
    response = client.get("/api/v1/expenses?date_from=2024-06-10&date_to=2024-06-20")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_filter_date_from_after_date_to_returns_400(client: TestClient):
    response = client.get(
        "/api/v1/expenses?date_from=2024-06-20&date_to=2024-06-10"
    )
    assert response.status_code == 400


def test_empty_list_when_no_expenses(client: TestClient):
    response = client.get("/api/v1/expenses")
    assert response.status_code == 200
    assert response.json() == []
