from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.avis import Avis
from app.models.reservation import Reservation
from app.models.user import User
from app.repositories.avis import AvisRepository
import app.services.reservation as reservation_service


def _set_reservation_status(
    db: Session,
    reservation_id: int,
    statut: str,
) -> None:
    reservation = db.get(Reservation, reservation_id)
    assert reservation is not None
    reservation.statut = statut
    db.flush()


def test_ac_02_1_emprunteur_depose_avis_associe_au_preteur(
    client_bob: TestClient,
    reservation_active: dict,
    alice: User,
    bob: User,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 5, "commentaire": "Prêt très agréable."},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["emprunteur_display_name_snapshot"] == "Bob"
    assert "email" not in data
    assert "password_hash" not in data

    avis = db.get(Avis, data["id"])
    assert avis is not None
    assert avis.emprunteur_id == bob.id
    assert avis.preteur_id == alice.id
    assert avis.emprunteur_display_name_snapshot == bob.display_name
    assert avis.preteur_display_name_snapshot == alice.display_name


def test_ac_02_2_avis_accepte_malgre_degradation_ou_desaccord(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={
            "note": 2,
            "commentaire": "L’objet a été rendu abîmé malgré mon désaccord.",
        },
    )

    assert response.status_code == 201
    assert response.json()["note"] == 2


@pytest.mark.parametrize("statut", ["active", "annulee"])
def test_ac_02_3_avis_refuse_si_reservation_non_terminee(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
    statut: str,
) -> None:
    _set_reservation_status(db, reservation_active["id"], statut)

    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 4},
    )

    assert response.status_code == 409


def test_ac_02_4_avis_refuse_si_non_emprunteur(
    client_alice: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = client_alice.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 4},
    )

    assert response.status_code == 403


def test_ac_02_5_avis_reservation_absente(
    client_bob: TestClient,
) -> None:
    response = client_bob.post(
        "/reservations/999999/avis",
        json={"note": 4},
    )

    assert response.status_code == 404


def test_ac_02_6_second_avis_en_conflit(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")
    url = f"/reservations/{reservation_active['id']}/avis"

    first_response = client_bob.post(url, json={"note": 4})
    second_response = client_bob.post(url, json={"note": 5})

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_doublon_concurrent_reste_un_conflit(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")
    url = f"/reservations/{reservation_active['id']}/avis"
    first_response = client_bob.post(url, json={"note": 4})
    assert first_response.status_code == 201

    monkeypatch.setattr(
        AvisRepository,
        "get_by_reservation_id",
        lambda self, reservation_id: None,
    )
    conflict_response = client_bob.post(url, json={"note": 5})

    assert conflict_response.status_code == 409


@pytest.mark.parametrize("note", [0, 6, 2.5, "4", True])
def test_ac_02_7_note_invalide_refusee(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
    note: object,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": note},
    )

    assert response.status_code == 422


def test_ac_02_7_commentaire_aux_limites(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")
    url = f"/reservations/{reservation_active['id']}/avis"
    mots = ["mot"] * 50

    trop_long = client_bob.post(
        url,
        json={"note": 5, "commentaire": " ".join(mots + ["supplémentaire"])},
    )
    assert trop_long.status_code == 422

    commentaire = " \t " + "   ".join(mots) + " \n"
    a_la_limite = client_bob.post(
        url,
        json={"note": 5, "commentaire": commentaire},
    )

    assert a_la_limite.status_code == 201
    assert a_la_limite.json()["commentaire"] == commentaire.strip()


def test_commentaire_vide_ou_blanc_est_absent(
    client_bob: TestClient,
    reservation_active: dict,
    item_velo: dict,
    bob: User,
    db: Session,
) -> None:
    seconde_reservation = Reservation(
        item_id=item_velo["id"],
        borrower_id=bob.id,
        date_debut=date(2027, 3, 1),
        date_fin=date(2027, 3, 2),
        statut="terminee",
    )
    db.add(seconde_reservation)
    db.flush()

    response = client_bob.post(
        f"/reservations/{seconde_reservation.id}/avis",
        json={"note": 4, "commentaire": " \t\n "},
    )

    assert response.status_code == 201
    assert response.json()["commentaire"] is None


def test_ac_02_8_depot_avis_sans_authentification(
    anonymous_client: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = anonymous_client.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 5},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_ac_02_9_avis_sans_route_modification_ni_suppression(
    client_bob: TestClient,
    reservation_active: dict,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")
    url = f"/reservations/{reservation_active['id']}/avis"
    creation = client_bob.post(url, json={"note": 4})
    assert creation.status_code == 201

    modification = client_bob.patch(url, json={"note": 1})
    suppression = client_bob.delete(url)

    assert modification.status_code == 405
    assert suppression.status_code == 405
    avis = db.get(Avis, creation.json()["id"])
    assert avis is not None
    assert avis.note == 4


def test_ac_02_10_avis_conserve_apres_suppression_entite_liee(
    client_bob: TestClient,
    reservation_active: dict,
    alice: User,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")
    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 5},
    )
    assert response.status_code == 201
    avis_id = response.json()["id"]
    preteur_id = alice.id

    db.delete(alice)
    db.flush()
    db.expire_all()

    avis = db.get(Avis, avis_id)
    assert avis is not None
    assert avis.reservation_id is None
    assert avis.preteur_id == preteur_id
    assert avis.preteur_display_name_snapshot == "Alice"
    assert avis.emprunteur_display_name_snapshot == "Bob"


def test_depot_avis_refuse_les_identifiants_du_corps(
    client_bob: TestClient,
    reservation_active: dict,
    alice: User,
    bob: User,
    db: Session,
) -> None:
    _set_reservation_status(db, reservation_active["id"], "terminee")

    response = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={
            "note": 5,
            "emprunteur_id": alice.id,
            "preteur_id": bob.id,
        },
    )

    assert response.status_code == 422


def test_ac_03_1_reputation_identite_nombre_commentaire_et_moyenne_une_decimale(
    client_alice: TestClient,
    client_bob: TestClient,
    client_charlie: TestClient,
    reservation_active: dict,
    item_velo: dict,
    alice: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 3, 16),
    )
    seconde = client_charlie.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-02-10",
            "date_fin": "2027-02-15",
        },
    )
    assert seconde.status_code == 201

    troisieme = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo["id"],
            "date_debut": "2027-03-10",
            "date_fin": "2027-03-15",
        },
    )
    assert troisieme.status_code == 201

    for reservation_id in (
        reservation_active["id"],
        seconde.json()["id"],
        troisieme.json()["id"],
    ):
        cloture = client_alice.post(
            f"/reservations/{reservation_id}/cloturer"
        )
        assert cloture.status_code == 200

    bob_avis = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 4, "commentaire": "Vélo propre."},
    )
    charlie_avis = client_charlie.post(
        f"/reservations/{seconde.json()['id']}/avis",
        json={"note": 5, "commentaire": "Prêt ponctuel."},
    )
    bob_second_avis = client_bob.post(
        f"/reservations/{troisieme.json()['id']}/avis",
        json={"note": 4, "commentaire": "Retour rapide."},
    )
    assert bob_avis.status_code == 201
    assert charlie_avis.status_code == 201
    assert bob_second_avis.status_code == 201

    response = client_charlie.get(f"/users/{alice.id}/avis")

    assert response.status_code == 200
    data = response.json()
    assert data["nombre_avis"] == 3
    assert data["moyenne"] == 4.3
    assert [
        avis["emprunteur_display_name_snapshot"] for avis in data["avis"]
    ] == ["Bob", "Charlie", "Bob"]
    assert [avis["commentaire"] for avis in data["avis"]] == [
        "Vélo propre.",
        "Prêt ponctuel.",
        "Retour rapide.",
    ]
    assert all(
        "email" not in avis and "password_hash" not in avis
        for avis in data["avis"]
    )


def test_liste_reservations_indique_si_avis_depose(
    client_alice: TestClient,
    client_bob: TestClient,
    client_charlie: TestClient,
    reservation_active: dict,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 1, 16),
    )
    cloture = client_alice.post(
        f"/reservations/{reservation_active['id']}/cloturer"
    )
    assert cloture.status_code == 200
    params = {"item_id": reservation_active["item_id"]}

    avant_avis = client_bob.get("/reservations", params=params)
    assert avant_avis.status_code == 200
    assert avant_avis.json()[0]["avis_depose"] is False

    depot = client_bob.post(
        f"/reservations/{reservation_active['id']}/avis",
        json={"note": 5},
    )
    assert depot.status_code == 201

    apres_avis = client_bob.get("/reservations", params=params)
    assert apres_avis.status_code == 200
    assert apres_avis.json()[0]["avis_depose"] is True

    autre_emprunteur = client_charlie.get("/reservations", params=params)
    assert autre_emprunteur.status_code == 200
    assert autre_emprunteur.json() == []


def test_ac_03_2_consultation_avis_sans_authentification(
    anonymous_client: TestClient,
    alice: User,
) -> None:
    response = anonymous_client.get(f"/users/{alice.id}/avis")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_ac_03_3_preteur_sans_avis_sans_moyenne(
    client_bob: TestClient,
    alice: User,
) -> None:
    response = client_bob.get(f"/users/{alice.id}/avis")

    assert response.status_code == 200
    assert response.json() == {
        "preteur_id": alice.id,
        "avis": [],
        "nombre_avis": 0,
        "moyenne": None,
    }


def test_ac_03_4_preteur_inexistant(
    client_bob: TestClient,
) -> None:
    response = client_bob.get("/users/999999/avis")

    assert response.status_code == 404
