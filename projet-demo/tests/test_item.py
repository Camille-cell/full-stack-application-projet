# tests/test_item.py
from fastapi.testclient import TestClient
from app.main import app


def test_get_item(client: TestClient, item_velo: dict) -> None:
    response = client.get(f"/items/{item_velo['id']}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["titre"] == "Vélo de ville"

def test_create_item(client: TestClient) -> None:
    response = client.post("/items", json={
        "titre": "Vélo de montagne",
        "description": "Pour les sentiers escarpés",
        "tarif_jour": 12.0,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["titre"] == "Vélo de montagne"
    assert data["description"] == "Pour les sentiers escarpés"
    assert data["tarif_jour"] == 12.0

def test_get_item_inexistant(client:TestClient) -> None:
    response = client.get("/items/9999")
    assert response.status_code == 404

def test_update_item(client: TestClient, item_velo: dict) -> None:
    response = client.put(
        f"/items/{item_velo['id']}",
        json={
            "titre": "VTT",
            "description": "VTT tout terrain",
            "tarif_jour": 15.0,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["titre"] == "VTT"
    assert data["tarif_jour"] == 15.0

def test_patch_item(client: TestClient, item_velo: dict) -> None:
    response = client.patch(
        f"/items/{item_velo['id']}",
        json={"tarif_jour": 10.0},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == item_velo["id"]
    assert data["tarif_jour"] == 10.0
    assert data["titre"] == "Vélo de ville"

def test_delete_item(client: TestClient, item_velo: dict) -> None:
    response = client.delete(f"/items/{item_velo['id']}")

    assert response.status_code == 204

    response = client.get(f"/items/{item_velo['id']}")

    assert response.status_code == 404

def test_create_item_tarif_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "Test",
            "tarif_jour": -10,
        },
    )

    assert response.status_code == 422

def test_create_item_titre_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Ve",
            "description": "Test",
            "tarif_jour": 10,
        },
    )
    assert response.status_code == 422

def test_create_item_description_invalide(client: TestClient) -> None:
    response = client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "D" * 1001,
            "tarif_jour": 10,
        },
    )
    assert response.status_code == 422


