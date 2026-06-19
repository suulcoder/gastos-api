from fastapi.testclient import TestClient


VALID_EXPENSE = {
    "amount": 25.50,
    "category": "Comida",
    "description": "Almuerzo restaurante",
    "date": "2024-06-15",
}


def test_create_expense_returns_201(client: TestClient):
    response = client.post("/api/v1/expenses", json=VALID_EXPENSE)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["amount"] == 25.50
    assert data["category"] == "Comida"
    assert data["description"] == "Almuerzo restaurante"
    assert data["date"] == "2024-06-15"


def test_create_expense_amount_zero_returns_422(client: TestClient):
    payload = {**VALID_EXPENSE, "amount": 0}
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 422


def test_create_expense_negative_amount_returns_422(client: TestClient):
    payload = {**VALID_EXPENSE, "amount": -5}
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 422


def test_create_expense_invalid_category_returns_422(client: TestClient):
    payload = {**VALID_EXPENSE, "category": "Moda"}
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 422
    assert "Categoría" in response.json()["detail"][0]["msg"]


def test_create_expense_empty_description_returns_422(client: TestClient):
    payload = {**VALID_EXPENSE, "description": "   "}
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 422


def test_get_expense_not_found_returns_404(client: TestClient):
    response = client.get("/api/v1/expenses/999")
    assert response.status_code == 404


def test_delete_expense_not_found_returns_404(client: TestClient):
    response = client.delete("/api/v1/expenses/999")
    assert response.status_code == 404


def test_update_expense_not_found_returns_404(client: TestClient):
    response = client.put("/api/v1/expenses/999", json=VALID_EXPENSE)
    assert response.status_code == 404


def test_delete_expense_returns_204(client: TestClient):
    client.post("/api/v1/expenses", json=VALID_EXPENSE)
    response = client.delete("/api/v1/expenses/1")
    assert response.status_code == 204
    assert client.get("/api/v1/expenses/1").status_code == 404


def test_update_expense_returns_200(client: TestClient):
    client.post("/api/v1/expenses", json=VALID_EXPENSE)
    updated = {**VALID_EXPENSE, "amount": 99.99, "description": "Cena actualizada"}
    response = client.put("/api/v1/expenses/1", json=updated)
    assert response.status_code == 200
    assert response.json()["amount"] == 99.99
    assert response.json()["description"] == "Cena actualizada"
