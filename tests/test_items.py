"""Tests for items API endpoints."""
from fastapi.testclient import TestClient


def test_create_item(client: TestClient):
    """Test creating a new item."""
    response = client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "price": 29.99, "is_offer": False},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Item"
    assert data["price"] == 29.99
    assert "id" in data


def test_list_items(client: TestClient):
    """Test listing all items."""
    # Create an item first
    client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "price": 29.99},
    )

    response = client.get("/api/v1/items/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_get_item(client: TestClient):
    """Test getting a specific item."""
    # Create an item first
    create_response = client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "price": 29.99},
    )
    item_id = create_response.json()["id"]

    response = client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == item_id
    assert data["name"] == "Test Item"


def test_get_nonexistent_item(client: TestClient):
    """Test getting a nonexistent item."""
    response = client.get("/api/v1/items/nonexistent-id")
    assert response.status_code == 404


def test_update_item(client: TestClient):
    """Test updating an item."""
    # Create an item first
    create_response = client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "price": 29.99},
    )
    item_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/items/{item_id}",
        json={"name": "Updated Item", "price": 39.99},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Item"
    assert data["price"] == 39.99


def test_delete_item(client: TestClient):
    """Test deleting an item."""
    # Create an item first
    create_response = client.post(
        "/api/v1/items/",
        json={"name": "Test Item", "price": 29.99},
    )
    item_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/items/{item_id}")
    assert response.status_code == 204

    # Verify it's deleted
    response = client.get(f"/api/v1/items/{item_id}")
    assert response.status_code == 404
