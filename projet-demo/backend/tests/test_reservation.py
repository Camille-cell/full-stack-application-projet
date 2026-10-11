# tests/test_reservation.py
from fastapi.testclient import TestClient
from app.main import app

def test_get_reservation(
    client: TestClient,
    reservation_active: dict,
) -> None:
    response = client.get(
        f"/reservations/{reservation_active['id']}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == reservation_active["id"]
    assert data["statut"] == "active"

def test_get_reservation_inexistante(client: TestClient) -> None:
    response = client.get("/reservations/999999")

    assert response.status_code == 404

def test_annuler_reservation(
    client: TestClient,
    reservation_active: dict,
) -> None:
    response = client.post(
        f"/reservations/{reservation_active['id']}/annuler"
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"

def test_annuler_reservation_deux_fois(
    client: TestClient,
    reservation_active: dict,
) -> None:
    reservation_id = reservation_active["id"]

    response = client.post(f"/reservations/{reservation_id}/annuler")
    assert response.status_code == 200

    response = client.post(f"/reservations/{reservation_id}/annuler")
    assert response.status_code == 409

def test_date_debut_postérieure_à_date_fin(client: TestClient) -> None:
    response = client.post(
        "/reservations",
        json={
            "item_id": 1,
            "date_debut": "2024-01-10",
            "date_fin": "2024-01-05",
        },
    )

    assert response.status_code == 422
    assert "date_fin doit être strictement postérieure à date_debut" in (response.json()["detail"][0]["msg"] 
        
    )