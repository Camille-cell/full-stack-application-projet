
from datetime import date

from fastapi.testclient import TestClient
import pytest

import app.services.reservation as reservation_service
from app.models.reservation import Reservation


def test_get_reservation(
    client_bob: TestClient,
    reservation_active: dict,
) -> None:
    response = client_bob.get(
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
    response = client.patch(
        f"/reservations/{reservation_active['id']}",
        json={"statut": "annulee"},
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_reservation_deux_fois(
    client: TestClient,
    reservation_active: dict,
) -> None:
    reservation_id = reservation_active["id"]

    # Première annulation
    response = client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "annulee"},
    )
    assert response.status_code == 200

    # Deuxième annulation
    response = client.patch(
        f"/reservations/{reservation_id}",
        json={"statut": "annulee"},
    )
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

    assert (
        "date_fin doit être strictement postérieure à date_debut"
        in response.json()["detail"][0]["msg"]
    )


def test_reserver_anonyme(
    anonymous_client: TestClient,
    item_velo: dict,
) -> None:
    response = anonymous_client.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-02-10",
            "date_fin": "2027-02-15",
        },
    )
    assert response.status_code == 401


def test_ac_02_3_cloturer_pret_echu_par_preteur(
    client_alice: TestClient,
    reservation_active: dict,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 1, 16),
    )
    response = client_alice.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"
    assert response.json()["terminee_at"] is not None


def test_ac_02_3_deuxieme_cloture_refusee(
    client_alice: TestClient,
    reservation_active: dict,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 1, 16),
    )
    url = f"/reservations/{reservation_active['id']}/cloturer"

    first_response = client_alice.post(url)
    second_response = client_alice.post(url)

    assert first_response.status_code == 200
    assert second_response.status_code == 409


@pytest.mark.parametrize(
    "reference_date",
    [date(2027, 1, 15), date(2027, 1, 14)],
    ids=["fin-aujourdhui", "fin-future"],
)
def test_ac_02_4_cloture_refusee_fin_aujourdhui_ou_future(
    client_alice: TestClient,
    reservation_active: dict,
    monkeypatch,
    reference_date: date,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: reference_date,
    )

    response = client_alice.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 409


def test_ac_01_2_cloture_sans_authentification(
    anonymous_client: TestClient,
    reservation_active: dict,
) -> None:
    response = anonymous_client.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 401


def test_ac_02_5_cloture_refusee_a_emprunteur(
    client_bob: TestClient,
    reservation_active: dict,
) -> None:
    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 403


def test_ac_02_6_cloture_refusee_a_tiers(
    client_charlie: TestClient,
    reservation_active: dict,
) -> None:
    response = client_charlie.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 403


def test_ac_03_4_cloture_reservation_absente(
    client_alice: TestClient,
) -> None:
    response = client_alice.post("/reservations/999999/cloturer")

    assert response.status_code == 404


def test_ac_03_5_cloture_reservation_inactive(
    client_alice: TestClient,
    reservation_active: dict,
    db,
) -> None:
    reservation = db.get(Reservation, reservation_active["id"])
    reservation.statut = "annulee"
    db.flush()

    response = client_alice.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )

    assert response.status_code == 409


def test_liste_reservations_actives_proprietaire(
    client_alice: TestClient,
    reservation_active: dict,
    db,
) -> None:
    db.add(
        Reservation(
            item_id=reservation_active["item_id"],
            borrower_id=reservation_active["borrower_id"],
            date_debut=date(2027, 2, 1),
            date_fin=date(2027, 2, 5),
            statut="annulee",
        )
    )
    db.flush()

    response = client_alice.get(
        f"/items/{reservation_active['item_id']}/reservations/actives"
    )

    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [
        reservation_active["id"]
    ]


def test_liste_reservations_actives_refuse_autre_utilisateur(
    client_charlie: TestClient,
    reservation_active: dict,
) -> None:
    response = client_charlie.get(
        f"/items/{reservation_active['item_id']}/reservations/actives"
    )

    assert response.status_code == 403


def test_liste_reservations_actives_anonyme(
    anonymous_client: TestClient,
    reservation_active: dict,
) -> None:
    response = anonymous_client.get(
        f"/items/{reservation_active['item_id']}/reservations/actives"
    )

    assert response.status_code == 401


def test_reserver_son_propre_materiel(
    client_alice: TestClient,
    item_velo: dict,
) -> None:
    response = client_alice.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-02-10",
            "date_fin": "2027-02-15",
        },
    )
    assert response.status_code == 403


def test_reserver_materiel_autre_utilisateur(
    client_bob: TestClient,
    item_velo: dict,
) -> None:
    response = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-02-10",
            "date_fin": "2027-02-15",
        },
    )
    assert response.status_code == 201


def test_annuler_reservation_anonyme(
    anonymous_client: TestClient,
    reservation_active: dict,
) -> None:
    response = anonymous_client.patch(
        f"/reservations/{reservation_active['id']}",
        json={"statut": "annulee"},
    )
    assert response.status_code == 401


def test_annuler_reservation_emprunteur(
    client_bob: TestClient,
    reservation_active: dict,
) -> None:
    response = client_bob.patch(
        f"/reservations/{reservation_active['id']}",
        json={"statut": "annulee"},
    )
    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_reservation_proprietaire(
    client_alice: TestClient,
    reservation_active: dict,
) -> None:
    response = client_alice.patch(
        f"/reservations/{reservation_active['id']}",
        json={"statut": "annulee"},
    )
    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_reservation_autre_utilisateur(
    client_charlie: TestClient,
    reservation_active: dict,
) -> None:
    response = client_charlie.patch(
        f"/reservations/{reservation_active['id']}",
        json={"statut": "annulee"},
    )
    assert response.status_code == 403



def test_historique_anonyme(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.get("/reservations")
    assert response.status_code == 401


def test_historique_proprietaire(
    client_bob: TestClient,
    reservation_active: dict,
) -> None:
    response = client_bob.get("/reservations")

    assert response.status_code == 200

    ids = [r["id"] for r in response.json()]
    assert reservation_active["id"] in ids


def test_historique_autre_utilisateur(
    client_charlie: TestClient,
    reservation_active: dict,
) -> None:
    response = client_charlie.get("/reservations")

    assert response.status_code == 200

    ids = [r["id"] for r in response.json()]
    assert reservation_active["id"] not in ids


def test_historique_reservations_isole_par_utilisateur(
    client_bob,
    client_charlie,
    reservation_active,
):
    # Bob est l'emprunteur de la réservation
    response_bob = client_bob.get("/reservations")

    assert response_bob.status_code == 200
    assert len(response_bob.json()) == 1

    # Charlie ne doit pas voir la réservation de Bob
    response_charlie = client_charlie.get("/reservations")

    assert response_charlie.status_code == 200
    assert response_charlie.json() == []

def test_proprietaire_ne_peut_pas_reserver_son_materiel(
        client_alice,
        item_velo,
    ):
        response = client_alice.post(
            "/reservations",
            json={
                "item_id": item_velo["id"],
                "date_debut": "2027-01-10",
                "date_fin": "2027-01-15",
            },
        )

        assert response.status_code == 403