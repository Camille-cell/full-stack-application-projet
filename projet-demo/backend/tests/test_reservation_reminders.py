from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.item import Item
from app.models.reservation import Reservation
import app.services.reservation as reservation_service
from app.services.reservation import ReservationService


def _create_item(db: Session, owner_id: int) -> Item:
    item = Item(
        owner_id=owner_id,
        titre="Matériel de test",
        description=None,
        tarif_jour=10,
    )
    db.add(item)
    db.flush()
    return item


def _create_reservation(
    db: Session,
    item_id: int,
    borrower_id: int,
    date_debut: date,
    date_fin: date,
    statut: str = "active",
) -> Reservation:
    reservation = Reservation(
        item_id=item_id,
        borrower_id=borrower_id,
        date_debut=date_debut,
        date_fin=date_fin,
        statut=statut,
    )
    db.add(reservation)
    db.flush()
    return reservation


def test_ac_01_1_rappel_debut_a_j7(
    db: Session,
    alice,
    bob,
) -> None:
    reference_date = date(2027, 2, 1)
    item = _create_item(db, alice.id)
    reservation = _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 2, 8),
        date(2027, 2, 10),
    )

    reminders = ReservationService(db).list_reminders(
        user_id=bob.id,
        reference_date=reference_date,
    )

    assert len(reminders) == 1
    assert reminders[0].reservation.id == reservation.id
    assert reminders[0].jours_avant_debut == 7
    assert reminders[0].jours_avant_fin is None


def test_ac_02_2_clotures_puis_echeances_proches(
    db: Session,
    alice,
    bob,
) -> None:
    reference_date = date(2027, 2, 1)
    item = _create_item(db, alice.id)
    overdue_recent = _create_reservation(
        db, item.id, bob.id, date(2027, 1, 30), date(2027, 1, 31)
    )
    overdue_older = _create_reservation(
        db, item.id, bob.id, date(2027, 1, 25), date(2027, 1, 28)
    )
    in_progress = _create_reservation(
        db, item.id, bob.id, date(2027, 1, 30), date(2027, 2, 2)
    )
    upcoming = _create_reservation(
        db, item.id, bob.id, date(2027, 2, 4), date(2027, 2, 6)
    )

    reminders = ReservationService(db).list_reminders(
        user_id=alice.id,
        reference_date=reference_date,
    )

    assert [reminder.reservation.id for reminder in reminders] == [
        overdue_recent.id,
        overdue_older.id,
        in_progress.id,
        upcoming.id,
    ]


def test_ac_01_3_debut_aujourdhui_et_fin_future_affichees_une_fois(
    db: Session,
    alice,
    bob,
) -> None:
    reference_date = date(2027, 2, 1)
    item = _create_item(db, alice.id)
    reservation = _create_reservation(
        db,
        item.id,
        bob.id,
        reference_date,
        date(2027, 2, 4),
    )

    reminders = ReservationService(db).list_reminders(
        user_id=bob.id,
        reference_date=reference_date,
    )

    assert len(reminders) == 1
    assert reminders[0].reservation.id == reservation.id
    assert reminders[0].jours_avant_debut == 0
    assert reminders[0].jours_avant_fin == 3
    assert reminders[0].a_cloturer is False
    assert reminders[0].peut_cloturer is False


def test_ac_01_8_exclut_debut_a_j8_et_conserve_pret_commence(
    db: Session,
    alice,
    bob,
) -> None:
    reference_date = date(2027, 2, 1)
    item = _create_item(db, alice.id)
    started = _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 1, 30),
        date(2027, 2, 4),
    )
    _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 2, 9),
        date(2027, 2, 12),
    )

    reminders = ReservationService(db).list_reminders(
        user_id=bob.id,
        reference_date=reference_date,
    )

    assert [reminder.reservation.id for reminder in reminders] == [started.id]
    assert reminders[0].jours_avant_debut is None
    assert reminders[0].jours_avant_fin == 3


def test_ac_01_5_fin_aujourdhui_et_echeance_passee(
    db: Session,
    alice,
    bob,
) -> None:
    reference_date = date(2027, 2, 1)
    item = _create_item(db, alice.id)
    ending_today = _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 1, 30),
        reference_date,
    )
    overdue = _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 1, 28),
        date(2027, 1, 31),
    )

    reminders = ReservationService(db).list_reminders(
        user_id=bob.id,
        reference_date=reference_date,
    )
    by_id = {reminder.reservation.id: reminder for reminder in reminders}

    assert by_id[ending_today.id].jours_avant_fin == 0
    assert by_id[ending_today.id].a_cloturer is False
    assert by_id[overdue.id].jours_avant_fin is None
    assert by_id[overdue.id].a_cloturer is True
    assert by_id[overdue.id].peut_cloturer is False

    lender_reminders = ReservationService(db).list_reminders(
        user_id=alice.id,
        reference_date=reference_date,
    )
    assert lender_reminders[0].reservation.id == overdue.id
    assert lender_reminders[0].peut_cloturer is True


def test_ac_01_7_statuts_inactifs_exclus(
    db: Session,
    alice,
    bob,
) -> None:
    item = _create_item(db, alice.id)
    for status in ("annulee", "terminee"):
        _create_reservation(
            db,
            item.id,
            bob.id,
            date(2027, 1, 30),
            date(2027, 2, 4),
            statut=status,
        )

    reminders = ReservationService(db).list_reminders(
        user_id=bob.id,
        reference_date=date(2027, 2, 1),
    )

    assert reminders == []


def test_rappels_agregent_emprunteur_et_proprietaire_seulement(
    db: Session,
    alice,
    bob,
    charlie,
) -> None:
    item = _create_item(db, alice.id)
    reservation = _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 2, 2),
        date(2027, 2, 4),
    )
    service = ReservationService(db)
    reference_date = date(2027, 2, 1)

    owner_reminders = service.list_reminders(alice.id, reference_date)
    borrower_reminders = service.list_reminders(bob.id, reference_date)
    unrelated_reminders = service.list_reminders(charlie.id, reference_date)

    assert [reminder.reservation.id for reminder in owner_reminders] == [
        reservation.id
    ]
    assert [reminder.reservation.id for reminder in borrower_reminders] == [
        reservation.id
    ]
    assert unrelated_reminders == []
    assert owner_reminders[0].reservation.item.owner.display_name == "Alice"
    assert owner_reminders[0].reservation.borrower.display_name == "Bob"


def test_ac_02_1_rappels_preteur_nom_affiche_sans_email(
    client_alice: TestClient,
    db: Session,
    alice,
    bob,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 2, 1),
    )
    item = _create_item(db, alice.id)
    _create_reservation(
        db,
        item.id,
        bob.id,
        date(2027, 2, 2),
        date(2027, 2, 4),
    )

    response = client_alice.get("/reservations/rappels")

    assert response.status_code == 200
    assert response.json()[0]["emprunteur_nom_affiche"] == "Bob"
    assert "email" not in response.json()[0]
    assert "bob@test.fr" not in response.text


def test_ac_02_6_api_rappels_limites_aux_participants(
    client_alice: TestClient,
    client_bob: TestClient,
    client_charlie: TestClient,
    db: Session,
    alice,
    bob,
    charlie,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        reservation_service,
        "business_today",
        lambda: date(2027, 2, 1),
    )
    item_alice = _create_item(db, alice.id)
    reservation_alice = _create_reservation(
        db,
        item_alice.id,
        bob.id,
        date(2027, 2, 2),
        date(2027, 2, 4),
    )
    item_charlie = _create_item(db, charlie.id)
    reservation_charlie = _create_reservation(
        db,
        item_charlie.id,
        bob.id,
        date(2027, 2, 3),
        date(2027, 2, 5),
    )

    alice_response = client_alice.get("/reservations/rappels")
    bob_response = client_bob.get("/reservations/rappels")
    charlie_response = client_charlie.get("/reservations/rappels")

    assert alice_response.status_code == 200
    assert [row["id"] for row in alice_response.json()] == [
        reservation_alice.id
    ]
    assert bob_response.status_code == 200
    assert {row["id"] for row in bob_response.json()} == {
        reservation_alice.id,
        reservation_charlie.id,
    }
    assert all(
        row["emprunteur_nom_affiche"] is None
        for row in bob_response.json()
    )
    assert charlie_response.status_code == 200
    assert [row["id"] for row in charlie_response.json()] == [
        reservation_charlie.id
    ]


def test_ac_03_3_api_rappels_anonyme_refusee(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.get("/reservations/rappels")

    assert response.status_code == 401
