import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client(monkeypatch):
    # для каждого теста создаётся новое приложение с начальными данными
    monkeypatch.setenv("APP_CONFIG", "examples/config.json")
    return TestClient(create_app())


def reserve(client, reservation_id, sku="A", quantity=1):
    body = {"id": reservation_id, "sku": sku, "quantity": quantity}
    return client.post("/reservations", json=body)


def test_start_state(client):
    response = client.get("/state")

    assert response.status_code == 200
    assert response.json() == {"available": {"A": 5}, "active_ids": []}


def test_create_and_cancel(client):
    response = reserve(client, "r1", quantity=5)
    assert response.status_code == 201
    assert response.json() == {"id": "r1"}
    assert client.get("/state").json() == {
        "available": {"A": 0},
        "active_ids": ["r1"],
    }

    response = client.delete("/reservations/r1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"available": {"A": 5}, "active_ids": []}


@pytest.mark.parametrize(
    "reservation_id, sku, quantity, status, code",
    [
        ("r1", "B", 0, 409, "duplicate_id"),
        ("r2", "B", 0, 404, "unknown_sku"),
        ("r2", "A", 0, 422, "invalid_quantity"),
        ("r2", "A", 10, 409, "insufficient_stock"),
    ],
)
def test_create_errors(client, reservation_id, sku, quantity, status, code):
    reserve(client, "r1")
    state_before = client.get("/state").json()

    response = reserve(client, reservation_id, sku, quantity)

    assert response.status_code == status
    assert response.json() == {"detail": code}
    assert client.get("/state").json() == state_before


def test_cancel_not_active(client):
    state_before = client.get("/state").json()

    response = client.delete("/reservations/r1")

    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert client.get("/state").json() == state_before


def test_id_stays_used_after_cancel(client):
    reserve(client, "r1")
    client.delete("/reservations/r1")

    response = reserve(client, "r1")

    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}


@pytest.mark.parametrize(
    "body",
    [
        {"sku": "A", "quantity": 1},
        {"id": "r1", "quantity": 1},
        {"id": "r1", "sku": "A"},
        {"id": "", "sku": "A", "quantity": 1},
        {"id": "r 1", "sku": "A", "quantity": 1},
        {"id": "r1", "sku": "A", "quantity": "1"},
        {"id": "r1", "sku": "A", "quantity": 1.5},
    ],
)
def test_wrong_body(client, body):
    response = client.post("/reservations", json=body)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_broken_json(client):
    response = client.post(
        "/reservations",
        content="{broken",
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_control_scenario(client):
    assert reserve(client, "r1", quantity=5).status_code == 201

    response = reserve(client, "r2")
    assert response.status_code == 409
    assert response.json() == {"detail": "insufficient_stock"}
    assert client.get("/state").json() == {
        "available": {"A": 0},
        "active_ids": ["r1"],
    }

    assert client.delete("/reservations/r1").status_code == 204
    assert reserve(client, "r2").status_code == 201
    assert client.get("/state").json() == {
        "available": {"A": 4},
        "active_ids": ["r2"],
    }
