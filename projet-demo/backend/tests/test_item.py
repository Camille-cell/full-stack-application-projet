# tests/test_item.py
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.core.exceptions import AccesRefuse
from app.services.item import ItemService
import pytest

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



def test_get_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_get_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_get_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.get(f"/items/{item_velo['id']}")
    assert response.status_code == 200


def test_create_item_anonyme(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.post(
        "/items",
        json={
            "titre": "Vélo",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )
    assert response.status_code == 401


def test_create_item_proprietaire(
    client_alice: TestClient,
    alice: User,
) -> None:
    response = client_alice.post(
        "/items",
        json={
            "titre": "Vélo Alice",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == alice.id


def test_create_item_autre_utilisateur(
    client_bob: TestClient,
    bob: User,
) -> None:
    response = client_bob.post(
        "/items",
        json={
            "titre": "Vélo Bob",
            "description": "Vélo de test",
            "tarif_jour": 10.0,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == bob.id


def test_update_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Nouveau titre",
            "description": "Modification",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 401


def test_update_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Vélo modifié",
            "description": "Modification Alice",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 200


def test_update_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.patch(
        f"/items/{item_velo['id']}",
        json={
            "titre": "Vélo modifié par Bob",
            "description": "Modification interdite",
            "tarif_jour": 12.0,
        },
    )
    assert response.status_code == 403


def test_delete_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 401


def test_delete_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 204


def test_delete_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 403



def test_delete_item_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 401


def test_delete_item_proprietaire(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 204


def test_delete_item_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.delete(f"/items/{item_velo['id']}")
    assert response.status_code == 403



def test_create_item_ignore_owner_id_envoye(
    client_alice: TestClient,
    alice: User,
    bob: User,
) -> None:
    response = client_alice.post(
        "/items",
        json={
            "titre": "Ordinateur",
            "description": "Ordinateur de test",
            "tarif_jour": 15.0,
            "owner_id": bob.id,
        },
    )

    assert response.status_code == 201
    assert response.json()["owner"]["id"] == alice.id
    assert response.json()["owner"]["id"] != bob.id


def test_supprimer_item_autre_utilisateur_refuse(
    db,
    alice: User,
    item_bob,
) -> None:
    service = ItemService(db)

    with pytest.raises(AccesRefuse):
        service.delete(
            item_id=item_bob.id,
            user_id=alice.id,
        )
